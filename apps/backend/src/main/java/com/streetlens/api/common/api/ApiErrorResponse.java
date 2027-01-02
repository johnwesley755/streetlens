package com.streetlens.api.common.api;

import java.util.List;

/**
 * Canonical StreetLens error envelope matching docs/api/openapi.yaml:
 * { "error": { "code": "...", "message": "...", "details": ["..."] } }
 */
public record ApiErrorResponse(ErrorBody error) {

    public record ErrorBody(String code, String message, List<String> details) {}

    public static ApiErrorResponse of(String code, String message, List<String> details) {
        return new ApiErrorResponse(new ErrorBody(code, message, details == null ? List.of() : List.copyOf(details)));
    }

    public static ApiErrorResponse of(String code, String message) {
        return of(code, message, List.of());
    }
}
