import requests


class Logger:

    def __init__(self, token):

        self.token = token

        self.url = "http://4.224.186.213/evaluation-service/logs"

    def log(self, stack, level, package, message):

        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

        payload = {
            "stack": stack,
            "level": level,
            "package": package,
            "message": message
        }

        try:

            requests.post(
                self.url,
                json=payload,
                headers=headers
            )

        except Exception as e:

            print(e)