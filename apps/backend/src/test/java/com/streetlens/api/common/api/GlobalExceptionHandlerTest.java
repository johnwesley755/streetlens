package com.streetlens.api.common.api;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import jakarta.validation.ConstraintViolation;
import jakarta.validation.ConstraintViolationException;
import jakarta.validation.Path;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.springframework.core.MethodParameter;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.validation.BeanPropertyBindingResult;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;

class GlobalExceptionHandlerTest {

    private final GlobalExceptionHandler handler = new GlobalExceptionHandler();

    @Test
    void handlesMethodArgumentNotValidWithCanonicalEnvelope() throws NoSuchMethodException {
        BeanPropertyBindingResult bindingResult = new BeanPropertyBindingResult(new Object(), "req");
        bindingResult.addError(new FieldError("req", "description", "must be between 10 and 500 characters"));
        MethodParameter parameter = new MethodParameter(
                GlobalExceptionHandlerTest.class.getDeclaredMethod("dummyEndpoint", String.class), 0);
        MethodArgumentNotValidException ex = new MethodArgumentNotValidException(parameter, bindingResult);

        ResponseEntity<ApiErrorResponse> response = handler.handleValidation(ex);

        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode());
        assertEquals("VALIDATION_ERROR", response.getBody().error().code());
        assertEquals(List.of("description: must be between 10 and 500 characters"), response.getBody().error().details());
    }

    @Test
    @SuppressWarnings("unchecked")
    void handlesConstraintViolationWithCanonicalEnvelope() {
        ConstraintViolation<Object> violation = mock(ConstraintViolation.class);
        Path path = mock(Path.class);
        when(path.toString()).thenReturn("size");
        when(violation.getPropertyPath()).thenReturn(path);
        when(violation.getMessage()).thenReturn("must be less than or equal to 50");

        ResponseEntity<ApiErrorResponse> response =
                handler.handleConstraintViolation(new ConstraintViolationException(Set.of(violation)));

        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode());
        assertEquals("VALIDATION_ERROR", response.getBody().error().code());
        assertTrue(response.getBody().error().details().contains("size: must be less than or equal to 50"));
    }

    @Test
    void handlesIllegalArgumentAsBadRequest() {
        ResponseEntity<ApiErrorResponse> response = handler.handleBadRequest(new IllegalArgumentException("invalid bbox"));

        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode());
        assertEquals("BAD_REQUEST", response.getBody().error().code());
        assertEquals("invalid bbox", response.getBody().error().message());
    }

    @Test
    void handlesIllegalStateAsConflict() {
        ResponseEntity<ApiErrorResponse> response = handler.handleConflict(new IllegalStateException("Report is not draft"));

        assertEquals(HttpStatus.CONFLICT, response.getStatusCode());
        assertEquals("CONFLICT", response.getBody().error().code());
        assertEquals("Report is not draft", response.getBody().error().message());
    }

    @Test
    void handlesAccessDeniedAsForbidden() {
        ResponseEntity<ApiErrorResponse> response = handler.handleForbidden(new AccessDeniedException("secret role info"));

        assertEquals(HttpStatus.FORBIDDEN, response.getStatusCode());
        assertEquals("FORBIDDEN", response.getBody().error().code());
        assertEquals("Access denied", response.getBody().error().message());
        assertFalse(response.getBody().error().message().contains("secret"));
    }

    @Test
    void handlesUnexpectedExceptionWithoutLeakingDetails() {
        ResponseEntity<ApiErrorResponse> response = handler.handleUnexpected(new RuntimeException("secret-db-password"));

        assertEquals(HttpStatus.INTERNAL_SERVER_ERROR, response.getStatusCode());
        assertEquals("INTERNAL_ERROR", response.getBody().error().code());
        assertEquals("An unexpected error occurred", response.getBody().error().message());
        assertFalse(response.getBody().error().message().contains("secret-db-password"));
    }

    @SuppressWarnings("unused")
    private void dummyEndpoint(String value) {}
}
