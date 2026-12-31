import pytest
from pydantic import ValidationError
from task import Task
from plan import Plan


def test_independent_tasks():
    task_a = Task(instruction="Research market")
    task_b = Task(instruction="Calculate revenue")

    plan = Plan(
        objective="Evaluate business",
        tasks=[task_a, task_b]
    )

    assert len(plan.tasks) == 2
    assert plan.execution_status == "pending"

def test_duplicate_ids():
    task_a = Task(id="A", instruction="Research market")
    task_b = Task(id="A", instruction="Calculate revenue")

    with pytest.raises(ValidationError, match="Duplicate task IDs detected"):
        Plan(
            objective="Evaluate business",
            tasks=[task_a, task_b]
        )

def test_missing_dependency():
    task_a = Task(id="A", instruction="Research", dependencies=["B"])

    with pytest.raises(ValidationError, match="Invalid task dependency"):
        Plan(objective="Evaluate business", tasks=[task_a])

def test_self_dependency():
    task_a = Task(id="A", instruction="Research", dependencies=["A"])

    with pytest.raises(ValidationError, match="Invalid task dependency"):
        Plan(objective="Evaluate business", tasks=[task_a])

def test_circular_dependency():
    task_a = Task(id="A", instruction="Research", dependencies=["B"])
    task_b = Task(id="B", instruction="Analyze", dependencies=["C"])
    task_c = Task(id="C", instruction="Calculate", dependencies=["A"])

    with pytest.raises(ValidationError, match="Circular dependency detected"):
        Plan(objective="Evaluate business", tasks=[task_a, task_b, task_c])

def test_linear_dependencies():
    task_a = Task(id="A", instruction="Research")
    task_b = Task(id="B", instruction="Analyze", dependencies=["A"])
    task_c = Task(id="C", instruction="Calculate", dependencies=["B"])

    plan = Plan(
        objective="Evaluate business",
        tasks=[task_a, task_b, task_c]
    )

    assert len(plan.tasks) == 3
    assert plan.execution_status == "pending"

def test_shared_dependencies():
    task_d = Task(id="D", instruction="Research")
    task_b = Task(id="B", instruction="Calculate revenue", dependencies=["D"])
    task_c = Task(id="C", instruction="Calculate costs", dependencies=["D"])
    task_a = Task(id="A", instruction="Calculate profit", dependencies=["B", "C"])

    plan = Plan(
        objective="Evaluate business",
        tasks=[task_a, task_b, task_c, task_d]
    )

    assert len(plan.tasks) == 4
    assert plan.execution_status == "pending"

def test_disconnected_cycle():
    task_a = Task(id="A", instruction="Research")
    task_b = Task(id="B", instruction="Analyze", dependencies=["A"])

    task_c = Task(id="C", instruction="Calculate", dependencies=["D"])
    task_d = Task(id="D", instruction="Review", dependencies=["C"])

    with pytest.raises(ValidationError, match="Circular dependency detected"):
        Plan(
            objective="Evaluate business",
            tasks=[task_a, task_b, task_c, task_d]
        )