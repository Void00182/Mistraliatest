import json
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path
from mistralai.client.errors import SDKError
from mistralai_capabilities.workflows.client import get_client
from pydantic import BaseModel, Field
from worker.models import ProductionInput, ProductionState

router = APIRouter()


class CreateProductionRequest(BaseModel):
    theme: str = Field(min_length=3, max_length=500)
    duration_seconds: int = Field(default=60, ge=15, le=180)


class ScriptDecisionRequest(BaseModel):
    approved: bool
    feedback: str = ""


class StyleDecisionRequest(BaseModel):
    style: str = Field(min_length=1, max_length=100)
    provider: str = Field(min_length=1, max_length=100)


class FinalDecisionRequest(BaseModel):
    approved: bool
    feedback: str = ""


class ProductionCreated(BaseModel):
    execution_id: str
    status: str


class ProductionStateResponse(ProductionState):
    pass


class SignalAccepted(BaseModel):
    message: str


def workflow_error(error: SDKError) -> HTTPException:
    response = getattr(error, "raw_response", None)
    status = getattr(response, "status_code", 502)
    if status == 404:
        return HTTPException(status_code=404, detail="Production introuvable")
    if status == 409:
        return HTTPException(status_code=409, detail="L'exécution est déjà terminée")
    return HTTPException(status_code=502, detail="Le service Workflows a échoué")


@router.post("", operation_id="create_production")
async def create_production(request: CreateProductionRequest) -> ProductionCreated:
    try:
        client = await get_client()
        execution = await client.workflows.execute_workflow_async(
            workflow_identifier="studio-tiktok-production",
            input=ProductionInput(
                theme=request.theme,
                duration_seconds=request.duration_seconds,
            ).model_dump(mode="json"),
            wait_for_result=False,
        )
    except SDKError as error:
        raise workflow_error(error) from error
    return ProductionCreated(execution_id=execution.execution_id, status=str(execution.status))


@router.get("/{execution_id}", operation_id="get_production")
async def get_production(
    execution_id: Annotated[str, Path()],
) -> ProductionStateResponse:
    try:
        client = await get_client()
        response = await client.workflows.executions.query_workflow_execution_async(
            execution_id=execution_id,
            name="get_status",
        )
    except SDKError as error:
        raise workflow_error(error) from error
    data = response.result
    if isinstance(data, str):
        data = json.loads(data)
    return ProductionStateResponse.model_validate(data)


@router.post("/{execution_id}/script", operation_id="decide_script")
async def decide_script(
    execution_id: Annotated[str, Path()],
    request: ScriptDecisionRequest,
) -> SignalAccepted:
    try:
        client = await get_client()
        response = await client.workflows.executions.signal_workflow_execution_async(
            execution_id=execution_id,
            name="script_decision",
            input=request.model_dump(mode="json"),
        )
    except SDKError as error:
        raise workflow_error(error) from error
    return SignalAccepted(message=response.message or "Décision du scénario acceptée")


@router.post("/{execution_id}/style", operation_id="choose_style")
async def choose_style(
    execution_id: Annotated[str, Path()],
    request: StyleDecisionRequest,
) -> SignalAccepted:
    try:
        client = await get_client()
        response = await client.workflows.executions.signal_workflow_execution_async(
            execution_id=execution_id,
            name="style_decision",
            input=request.model_dump(mode="json"),
        )
    except SDKError as error:
        raise workflow_error(error) from error
    return SignalAccepted(message=response.message or "Choix du style accepté")


@router.post("/{execution_id}/final", operation_id="decide_final")
async def decide_final(
    execution_id: Annotated[str, Path()],
    request: FinalDecisionRequest,
) -> SignalAccepted:
    try:
        client = await get_client()
        response = await client.workflows.executions.signal_workflow_execution_async(
            execution_id=execution_id,
            name="final_decision",
            input=request.model_dump(mode="json"),
        )
    except SDKError as error:
        raise workflow_error(error) from error
    return SignalAccepted(message=response.message or "Décision finale acceptée")
