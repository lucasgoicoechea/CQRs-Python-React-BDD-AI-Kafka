"""Contract-test examples proving HTTP and Lambda share application inputs."""

from order_journey.application.commands import CreateOrder
from order_journey.entrypoints.lambda_handlers import configure, dispatch_command, handle_command


def test_lambda_command_delegates_to_application_bus(command_bus) -> None:
    response = dispatch_command(
        {"headers": {"x-correlation-id": "trace-123"}, "body": '{"type": "CreateOrder", "customer_id": "customer-1"}'},
        None,
        command_bus=command_bus,
    )

    assert response["statusCode"] == 202
    assert isinstance(command_bus.last_command, CreateOrder)
    assert command_bus.last_command.customer_id == "customer-1"
    assert command_bus.last_command.correlation_id == "trace-123"


def test_aws_handler_has_two_argument_signature(command_bus, query_bus) -> None:
    configure(command_bus=command_bus, query_bus=query_bus)

    response = handle_command(
        {
            "headers": {
                "x-correlation-id": "trace-123",
                "traceparent": "00-4bf92f3577b34da6a3ce929d0e0e4736-00f067aa0ba902b7-01",
            },
            "body": '{"type": "CreateOrder", "customer_id": "customer-1"}',
        },
        None,
    )

    assert response["headers"]["traceparent"].startswith("00-")
