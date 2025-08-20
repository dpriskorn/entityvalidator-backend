import logging
from contextlib import asynccontextmanager
from typing import Any

import redis.asyncio as redis
from fastapi import APIRouter, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache.decorator import cache
from starlette.responses import RedirectResponse

import config
from entityvalidator import (
    ApiError,
    EidError,
    EntityIdError,
    EntityValidator,
    WikibaseEntitySchemaDownloadError,
)
from entityvalidator.exceptions import (
    MissingInformationError,
    NoEntitySchemaDataError,
    WikibasePropertiesDownloadError,
)

logging.basicConfig(level=config.loglevel)
logger = logging.getLogger(__name__)


# noinspection PyShadowingNames,PyUnusedLocal
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Connect to the Wikimedia Cloud Redis instance
    redis_ = redis.from_url(
        "redis://redis.svc.tools.eqiad1.wikimedia.cloud:6379",
        encoding="utf8",
        decode_responses=True,
    )

    # Initialize FastAPICache with Redis backend
    FastAPICache.init(
        RedisBackend(redis_),
        prefix="entityvalidator-cache",  # namespace prefix for safety
    )

    yield


app = FastAPI(title="entityvalidator-backend", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or list of allowed origins
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)
router = APIRouter(prefix="/api/v1")


@app.get("/", include_in_schema=False)
def root_redirect():
    return RedirectResponse(url="/docs")


# Cache responses for 2 minutes
@cache(expire=120)
@router.get("/validate")
def validate_entities(
    # mandatory
    eid: str = Query(..., description="EntitySchema ID, ex. E100"),
    entity_ids: str = Query(
        ..., description="Comma-separated list of entity IDs, e.g. Q42,Q43"
    ),
    # We only support Wikidata for now
    # wikibase_url: str = Query(default="http://www.wikidata.org"),
    # mediawiki_api_url: str = Query(default="https://www.wikidata.org/w/api.php")
) -> dict[str, Any]:
    """
    Validate a list of entity IDs against a specific Wikibase entity schema.

    Args:
        eid (str): The EntitySchema ID to validate against (e.g., "E100").
        entity_ids (str): A comma-separated list of entity IDs to validate (max 100 IDs).

    Returns:
        dict: A dictionary containing the validation results:
            - results (list): Details of the validation.

    Example:
        {
          "results": [
            {
              "is_valid": true,
              "is_empty": false,
              "missing_properties": [],
              "required_properties": [],
              "incorrect_statements": [],
              "missing_statements": [],
              "properties_with_too_many_statements": [],
              "required_properties_that_are_missing": [],
              "optional_properties_that_are_missing": [],
              "properties_without_enough_correct_statements": [],
              "statements_with_property_that_is_not_allowed": [],
              "entity": "Q115097027"
            }
          ]
        }

    Raises:
        HTTPException: Raised in case of validation failure, missing data, API errors,
                       or unexpected exceptions.
    """
    # Split by comma and strip whitespace
    entity_list = [e.strip() for e in entity_ids.split(",") if e.strip()]
    unique_entity_list = list(set(entity_list))

    # Validate at least 1 entity
    if not unique_entity_list:
        raise HTTPException(
            status_code=400, detail="At least one entity ID must be provided."
        )
    # Optional: validate max length
    if len(unique_entity_list) > 100:
        raise HTTPException(status_code=400, detail="Maximum 100 entity IDs allowed.")

    logger.debug(f"Got {len(unique_entity_list)} entity IDs")
    try:
        entity_validator = EntityValidator(
            entity_ids=unique_entity_list,
            eid=eid,
        )
        return {
            "results": entity_validator.download_and_validate_and_get_results,
        }

    except (EntityIdError, EidError) as e:
        raise HTTPException(
            status_code=422,
            detail={"error": "Invalid entity id", "message": str(e)},
        ) from e
    except ApiError as e:
        raise HTTPException(
            status_code=502,
            detail={"error": "Upstream API failed", "message": str(e)},
        ) from e
    except (WikibaseEntitySchemaDownloadError, WikibasePropertiesDownloadError) as e:
        raise HTTPException(
            status_code=502,
            detail={"error": "Wikibase download failed", "message": str(e)},
        ) from e
    except (NoEntitySchemaDataError, MissingInformationError) as e:
        raise HTTPException(
            status_code=422,
            detail={"error": "Missing data", "message": str(e)},
        ) from e
    except Exception as e:
        logger.exception("Unexpected error during validation")
        raise HTTPException(
            status_code=500,
            detail={"error": "Internal server error", "message": str(e)},
        ) from e


app.include_router(router)
