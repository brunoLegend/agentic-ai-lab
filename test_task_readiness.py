import pytest
from task import Task
from plan import Plan


@pytest.fixture
def sample_plan():
    task_d = Task(id="D", instruction="Research market")
    task_b = Task(id="B", instruction="Calculate revenue", dependencies=["D"])
    task_c = Task(id="C", instruction="Calculate expenses", dependencies=["D"])
    task_a = Task(id="A", instruction="Calculate profit", dependencies=["B", "C"])

    return Plan(
        objective="Evaluate business",
        tasks=[task_a, task_b, task_c, task_d]
    )
def test_initial_ready_tasks(sample_plan):
    ready = sample_plan.get_ready_tasks()

    assert len(ready) == 1
    assert ready[0].id == "D"

def test_parallel_ready_tasks(sample_plan):
    sample_plan.tasks[3].execution_status = "completed"

    ready = sample_plan.get_ready_tasks()

    assert {task.id for task in ready} == {"B", "C"}

def test_partial_dependencies(sample_plan):
    sample_plan.tasks[3].execution_status = "completed"
    sample_plan.tasks[1].execution_status = "completed"
    sample_plan.tasks[2].execution_status = "running"

    ready = sample_plan.get_ready_tasks()

    assert ready == []

def test_all_dependencies_completed(sample_plan):
    sample_plan.tasks[3].execution_status = "completed"
    sample_plan.tasks[1].execution_status = "completed"
    sample_plan.tasks[2].execution_status = "completed"

    ready = sample_plan.get_ready_tasks()

    assert len(ready) == 1
    assert ready[0].id == "A"

def test_failed_dependency(sample_plan):
    sample_plan.tasks[3].execution_status = "failed"

    assert sample_plan.get_ready_tasks() == []

def test_completed_plan(sample_plan):
    for task in sample_plan.tasks:
        task.execution_status = "completed"

    assert sample_plan.get_ready_tasks() == []