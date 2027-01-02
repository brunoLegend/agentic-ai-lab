import pytest
from unittest.mock import Mock, patch, call

from task import Task
from plan import Plan
from plan_executor import PlanExecutor


@pytest.fixture
def executor():
    llm = Mock()
    llm.call_model.return_value.message.content = (
        "Task executed successfully"
    )

    return PlanExecutor(llm)


def test_single_task_execution(executor):
    task = Task(instruction="Execute task A")

    plan = Plan(
        objective="Execute single task",
        tasks=[task]
    )

    executor.execute(plan)

    assert task.execution_status == "completed"
    assert task.result == "Task executed successfully"
    assert plan.execution_status == "completed"


def test_independent_tasks_execution(executor):
    task_a = Task(instruction="Execute A")
    task_b = Task(instruction="Execute B")
    task_c = Task(instruction="Execute C")

    plan = Plan(
        objective="Execute independent tasks",
        tasks=[task_a, task_b, task_c]
    )

    executor.execute(plan)

    assert all(
        task.execution_status == "completed"
        for task in plan.tasks
    )
    assert plan.execution_status == "completed"


def test_dependent_tasks_execution(executor, capsys):
    task_a = Task(instruction="Execute A")

    task_b = Task(
        instruction="Execute B",
        dependencies=[task_a.id]
    )

    task_c = Task(
        instruction="Execute C",
        dependencies=[task_b.id]
    )

    plan = Plan(
        objective="Execute dependent tasks",
        tasks=[task_c, task_b, task_a]
    )

    executor.execute(plan)

    output = capsys.readouterr().out

    assert output.index("Execute A") < output.index("Execute B")
    assert output.index("Execute B") < output.index("Execute C")
    assert plan.execution_status == "completed"


def test_completed_plan(executor):
    task = Task(
        instruction="Execute A",
        execution_status="completed",
        result="Original result"
    )

    plan = Plan(
        objective="Already completed plan",
        tasks=[task]
    )

    executor.execute(plan)

    assert task.result == "Original result"
    executor.llm.call_model.assert_not_called()


def test_failed_plan(executor):
    task_a = Task(
        instruction="Execute A",
        execution_status="failed"
    )

    task_b = Task(instruction="Execute B")

    plan = Plan(
        objective="Failed plan",
        tasks=[task_a, task_b]
    )

    executor.execute(plan)

    assert task_a.execution_status == "failed"
    assert task_b.execution_status == "pending"
    assert task_b.result is None
    assert plan.execution_status == "failed"

    executor.llm.call_model.assert_not_called()


def test_no_ready_tasks(executor):
    task_a = Task(
        instruction="Execute A",
        execution_status="running"
    )

    task_b = Task(
        instruction="Execute B",
        dependencies=[task_a.id]
    )

    plan = Plan(
        objective="Blocked plan",
        tasks=[task_a, task_b]
    )

    with pytest.raises(
        RuntimeError,
        match="No ready tasks available"
    ):
        executor.execute(plan)


def test_task_execution_failure(executor):
    task_a = Task(instruction="Execute A")
    task_b = Task(instruction="Execute B")

    plan = Plan(
        objective="Test execution failure",
        tasks=[task_a, task_b]
    )

    executor.llm.call_model.side_effect = RuntimeError(
        "LLM unavailable"
    )

    executor.execute(plan)

    assert task_a.execution_status == "failed"
    assert task_a.result == "LLM unavailable"
    assert task_b.execution_status == "pending"
    assert plan.execution_status == "failed"

    assert executor.llm.call_model.call_count == 1


def test_dependency_results_passed_to_executor(executor):
    task_a = Task(instruction="Market research")

    task_b = Task(
        instruction="Financial analysis",
        dependencies=[task_a.id]
    )

    plan = Plan(
        objective="Evaluate business idea",
        tasks=[task_b, task_a]
    )

    with patch.object(
        executor,
        "execute_task",
        side_effect=["5,000 customers", "95,000 revenue"]
    ) as mock_execute:

        executor.execute(plan)

        assert mock_execute.call_args_list == [
            call(task_a, {}, plan.objective),
            call(
                task_b,
                {task_a.id: "5,000 customers"},
                plan.objective
            )
        ]

    assert task_a.result == "5,000 customers"
    assert task_b.result == "95,000 revenue"
    assert plan.execution_status == "completed"

def test_llm_context_propagation(executor):
    task_a = Task(instruction="Estimate customer demand")

    task_b = Task(
        instruction="Calculate revenue",
        dependencies=[task_a.id]
    )

    plan = Plan(
        objective="Evaluate business idea",
        tasks=[task_b, task_a]
    )

    response_a = Mock()
    response_a.message.content = "Estimated 5000 customers"

    response_b = Mock()
    response_b.message.content = "Estimated revenue: 95000"

    executor.llm.call_model.side_effect = [
        response_a,
        response_b
    ]

    executor.execute(plan)

    second_call = executor.llm.call_model.call_args_list[1]

    messages = second_call.args[0]
    user_prompt = messages[1]["content"]

    assert "Estimated 5000 customers" in user_prompt
    assert "Calculate revenue" in user_prompt
    assert plan.objective in user_prompt

    assert task_b.result == "Estimated revenue: 95000"
    assert plan.execution_status == "completed"