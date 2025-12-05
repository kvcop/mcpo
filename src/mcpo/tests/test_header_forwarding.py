
import pytest
from unittest.mock import MagicMock, AsyncMock
from fastapi import Request
from mcp import ClientSession, types
from mcpo.utils.main import get_tool_handler

# Mock Request
class MockRequest:
    def __init__(self, headers):
        self.headers = headers

@pytest.mark.asyncio
async def test_header_forwarding_enabled():
    # Setup
    endpoint_name = "test_tool"
    form_model_fields = {"arg1": (str, ...)}
    response_model_fields = {"result": (str, ...)}

    # Config to forward Authorization header
    client_header_forwarding_config = {
        "enabled": True,
        "whitelist": ["Authorization"]
    }

    session = AsyncMock(spec=ClientSession)
    session.call_tool.return_value = types.CallToolResult(content=[types.TextContent(type="text", text="success")])

    # Get handler
    handler = get_tool_handler(
        session,
        endpoint_name,
        form_model_fields,
        response_model_fields,
        client_header_forwarding_config
    )

    # Create request with header
    headers = {"Authorization": "Token test", "Other": "Ignore"}
    request = MockRequest(headers)

    # Get FormModel
    import inspect
    sig = inspect.signature(handler)
    FormModel = sig.parameters["form_data"].annotation

    form_data = FormModel(arg1="value1")

    # Call handler
    await handler(form_data, request)

    # Verify call_tool was called with meta
    session.call_tool.assert_called_once()
    call_kwargs = session.call_tool.call_args.kwargs

    assert "meta" in call_kwargs
    assert call_kwargs["meta"] == {"headers": {"Authorization": "Token test"}}

@pytest.mark.asyncio
async def test_header_forwarding_disabled():
    # Setup
    endpoint_name = "test_tool"
    form_model_fields = {"arg1": (str, ...)}
    response_model_fields = {"result": (str, ...)}

    # Config disabled
    client_header_forwarding_config = {
        "enabled": False
    }

    session = AsyncMock(spec=ClientSession)
    session.call_tool.return_value = types.CallToolResult(content=[types.TextContent(type="text", text="success")])

    # Get handler
    handler = get_tool_handler(
        session,
        endpoint_name,
        form_model_fields,
        response_model_fields,
        client_header_forwarding_config
    )

    # Create request with header
    headers = {"Authorization": "Token test"}
    request = MockRequest(headers)

    # Get FormModel
    import inspect
    sig = inspect.signature(handler)
    FormModel = sig.parameters["form_data"].annotation

    form_data = FormModel(arg1="value1")

    # Call handler
    await handler(form_data, request)

    # Verify call_tool was called with empty meta or no headers in meta
    session.call_tool.assert_called_once()
    call_kwargs = session.call_tool.call_args.kwargs

    # meta might be {} or None or missing depending on implementation details not strictly enforced,
    # but based on code it should be {}
    if "meta" in call_kwargs:
        assert call_kwargs["meta"] == {}

@pytest.mark.asyncio
async def test_header_forwarding_no_args_endpoint():
    # Setup
    endpoint_name = "test_tool_no_args"
    form_model_fields = {} # No args
    response_model_fields = None

    # Config to forward Authorization header
    client_header_forwarding_config = {
        "enabled": True,
        "whitelist": ["Authorization"]
    }

    session = AsyncMock(spec=ClientSession)
    session.call_tool.return_value = types.CallToolResult(content=[types.TextContent(type="text", text="success")])

    # Get handler
    handler = get_tool_handler(
        session,
        endpoint_name,
        form_model_fields,
        response_model_fields,
        client_header_forwarding_config
    )

    # Create request with header
    headers = {"Authorization": "Token test"}
    request = MockRequest(headers)

    # Call handler (no form data)
    await handler(request)

    # Verify call_tool was called with meta
    session.call_tool.assert_called_once()
    call_kwargs = session.call_tool.call_args.kwargs

    assert "meta" in call_kwargs
    assert call_kwargs["meta"] == {"headers": {"Authorization": "Token test"}}
