import requests
import sys
import os

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "logging middleware")
    )
)

from logger import Logger


TOKEN =  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJNYXBDbGFpbXMiOnsiYXVkIjoiaHR0cDovLzIwLjI0NC41Ni4xNDQvZXZhbHVhdGlvbi1zZXJ2aWNlIiwiZW1haWwiOiJtYWRodXZhcnNoaW5pa3VtYXIyNDFAZ21haWwuY29tIiwiZXhwIjoxNzc4OTI5Nzc3LCJpYXQiOjE3Nzg5Mjg4NzcsImlzcyI6IkFmZm9yZCBNZWRpY2FsIFRlY2hub2xvZ2llcyBQcml2YXRlIExpbWl0ZWQiLCJqdGkiOiIxMzgwZDlmZS1hOTI3LTRiZWYtYTE1Ny1jMmM4MGExN2I0NzgiLCJsb2NhbGUiOiJlbi1JTiIsIm5hbWUiOiJtYWRodXZhcnNoaW5pLmsiLCJzdWIiOiJmODc3NzBlMC0zNTQyLTRjYWItYTFkNC0xNDcwY2Q3YjlhOTIifSwiZW1haWwiOiJtYWRodXZhcnNoaW5pa3VtYXIyNDFAZ21haWwuY29tIiwibmFtZSI6Im1hZGh1dmFyc2hpbmkuayIsInJvbGxObyI6IjIybWlzMDMzNSIsImFjY2Vzc0NvZGUiOiJTZkZ1V2ciLCJjbGllbnRJRCI6ImY4Nzc3MGUwLTM1NDItNGNhYi1hMWQ0LTE0NzBjZDdiOWE5MiIsImNsaWVudFNlY3JldCI6Ikd2REtiUVlkQmN4R2tLek4ifQ.yq7Bjr6WZZMkYT04ki_UwcAb7MQ4vjayzULEY46n3t4"


logger = Logger(TOKEN)

DEPOT_API = "http://4.224.186.213/evaluation-service/depots"
VEHICLE_API = "http://4.224.186.213/evaluation-service/vehicles"


headers = {
    "Authorization": f"Bearer {TOKEN}"
}


def knapsack(tasks, hours):

    n = len(tasks)

    dp = [[0 for _ in range(hours + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):

        duration = tasks[i - 1]["Duration"]
        impact = tasks[i - 1]["Impact"]

        for h in range(hours + 1):

            if duration <= h:

                dp[i][h] = max(
                    impact + dp[i - 1][h - duration],
                    dp[i - 1][h]
                )

            else:

                dp[i][h] = dp[i - 1][h]

    selected_tasks = []

    h = hours

    for i in range(n, 0, -1):

        if dp[i][h] != dp[i - 1][h]:

            selected_tasks.append(tasks[i - 1])

            h -= tasks[i - 1]["Duration"]

    selected_tasks.reverse()

    return dp[n][hours], selected_tasks


logger.log(
    "backend",
    "info",
    "service",
    "Fetching depots"
)

depots_response = requests.get(
    DEPOT_API,
    headers=headers
)

depots = depots_response.json()["depots"]


logger.log(
    "backend",
    "info",
    "service",
    "Fetching vehicles"
)

vehicles_response = requests.get(
    VEHICLE_API,
    headers=headers
)

vehicles = vehicles_response.json()["vehicles"]


for depot in depots:

    depot_id = depot["ID"]
    hours = depot["MechanicHours"]

    logger.log(
        "backend",
        "info",
        "handler",
        f"Running scheduler for depot {depot_id}"
    )

    max_impact, selected_tasks = knapsack(
        vehicles,
        hours
    )


    print(f"Depot ID: {depot_id}")
    print(f"Mechanic Hours: {hours}")
    print(f"Maximum Impact: {max_impact}")

    total_duration = 0

    print("\nSelected Tasks:\n")

    for task in selected_tasks:

        total_duration += task["Duration"]

        print(
            f"TaskID: {task['TaskID']} | "
            f"Duration: {task['Duration']} | "
            f"Impact: {task['Impact']}"
        )

    print(f"\nTotal Duration: {total_duration}")
