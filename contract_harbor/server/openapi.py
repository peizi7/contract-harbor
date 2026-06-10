from typing import Dict


def openapi_document() -> Dict[str, object]:
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "Contract Harbor API",
            "version": "0.1.0",
            "description": "HTTP interface for validating local files against data contracts.",
        },
        "paths": {
            "/health": {
                "get": {
                    "summary": "Health check",
                    "responses": {"200": {"description": "Service is available"}},
                }
            },
            "/inspect": {
                "get": {
                    "summary": "Inspect a contract",
                    "parameters": [
                        {
                            "name": "contract",
                            "in": "query",
                            "required": True,
                            "schema": {"type": "string"},
                        }
                    ],
                    "responses": {"200": {"description": "Contract metadata and local history"}},
                }
            },
            "/validate": {
                "post": {
                    "summary": "Validate a data file",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "required": ["contract", "data"],
                                    "properties": {
                                        "contract": {"type": "string"},
                                        "data": {"type": "string"},
                                        "output": {"type": "string"},
                                        "update_snapshot": {"type": "boolean"},
                                        "max_rows": {"type": "integer"},
                                    },
                                }
                            }
                        },
                    },
                    "responses": {
                        "200": {"description": "Validation passed"},
                        "422": {"description": "Validation completed with contract failures"},
                    },
                }
            },
        },
    }

