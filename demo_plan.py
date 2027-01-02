from task import Task
from plan import Plan
from plan_executor import PlanExecutor
from llm_client import OllamaClient


if __name__ == "__main__":

    task_a = Task(
        instruction=(
            "Identify three potential revenue streams "
            "for an AI-powered invoice processing SaaS."
        )
    )

    task_b = Task(
        instruction=(
            "Evaluate the proposed revenue streams and "
            "select the most promising one. Explain why."
        ),
        dependencies=[task_a.id]
    )

    task_c = Task(
        instruction=(
            "Create a brief business strategy based on "
            "the selected revenue stream."
        ),
        dependencies=[task_b.id]
    )

    plan = Plan(
        objective="Develop a business strategy for an AI SaaS",
        tasks=[task_a, task_b, task_c]
    )

    llm = OllamaClient("gpt-oss:20b")
    executor = PlanExecutor(llm)

    executor.execute(plan)

    for task in plan.tasks:
        print(f"\nTask: {task.instruction}")
        print(f"Status: {task.execution_status}")
        print(f"Result:\n{task.result}")

    print(f"\nPlan status: {plan.execution_status}")