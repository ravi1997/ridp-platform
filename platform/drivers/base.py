import abc

class BaseDriver(abc.ABC):
    @abc.abstractmethod
    def validate_environment(self):
        """Verify that the host environment supports this driver."""
        pass

    @abc.abstractmethod
    def deploy_service(self, target_dir):
        """Deploy the service located in target_dir."""
        pass

    @abc.abstractmethod
    def get_service_status(self, app_name):
        """Return the status of the service."""
        pass
