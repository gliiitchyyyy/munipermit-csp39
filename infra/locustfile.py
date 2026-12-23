from locust import HttpUser, between, task


class PermitReadOnlyLoad(HttpUser):
    """Fictional public register load, no sensitive information or state changes."""
    wait_time = between(1, 3)

    @task(3)
    def register(self):
        self.client.get("/api/public/permits", name="public register")

    @task(1)
    def frontend(self):
        self.client.get("/", name="frontend homepage")
