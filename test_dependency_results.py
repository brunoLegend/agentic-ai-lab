from plan import Plan
from task import Task


def test_no_dependencies():
    task = Task(instruction="Execute A")
    plan = Plan(objective="Test", tasks=[task])

    assert plan.get_dependency_results(task) == {}


def test_single_dependency():
    task_a = Task(
        instruction="Execute A",
        execution_status="completed",
        result="Result A"
    )

    task_b = Task(
        instruction="Execute B",
        dependencies=[task_a.id]
    )

    plan = Plan(objective="Test", tasks=[task_a, task_b])

    assert plan.get_dependency_results(task_b) == {
        task_a.id: "Result A"
    }


def test_multiple_dependencies():
    task_a = Task(
        instruction="Execute A",
        execution_status="completed",
        result="Result A"
    )

    task_b = Task(
        instruction="Execute B",
        execution_status="completed",
        result="Result B"
    )

    task_c = Task(
        instruction="Execute C",
        dependencies=[task_a.id, task_b.id]
    )

    plan = Plan(
        objective="Test",
        tasks=[task_a, task_b, task_c]
    )

    assert plan.get_dependency_results(task_c) == {
        task_a.id: "Result A",
        task_b.id: "Result B"
    }


def test_exclude_unrelated_tasks():
    task_a = Task(
        instruction="Execute A",
        execution_status="completed",
        result="Result A"
    )

    task_b = Task(
        instruction="Execute B",
        execution_status="completed",
        result="Result B"
    )

    task_c = Task(
        instruction="Execute C",
        dependencies=[task_a.id]
    )

    plan = Plan(
        objective="Test",
        tasks=[task_a, task_b, task_c]
    )

    assert plan.get_dependency_results(task_c) == {
        task_a.id: "Result A"
    }