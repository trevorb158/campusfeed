package com.campusfeed.api.config;

import jakarta.validation.ConstraintViolation;
import java.util.Map;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.context.request.WebRequest;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

/**
 * Keeps the default RFC 7807 responses but replaces the generic "Invalid request content."
 * text with a message that names the first field the user must fix.
 */
@RestControllerAdvice
public class ApiExceptionHandler extends ResponseEntityExceptionHandler {

    private static final Map<String, String> LABELS = Map.ofEntries(
            Map.entry("email", "Email"), Map.entry("password", "Password"),
            Map.entry("fullName", "Full name"), Map.entry("registrationNumber", "Registration number"),
            Map.entry("departmentId", "Department"), Map.entry("levelCode", "Study level"),
            Map.entry("gender", "Gender"), Map.entry("residence", "Residence"),
            Map.entry("loanStatus", "Funding status"), Map.entry("title", "Title"),
            Map.entry("body", "Content"), Map.entry("type", "Notice type"));

    @Override
    protected ResponseEntity<Object> handleMethodArgumentNotValid(MethodArgumentNotValidException ex,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        String detail = ex.getBindingResult().getFieldErrors().stream().findFirst()
                .map(ApiExceptionHandler::describe).orElse("Check the values you entered.");
        return handleExceptionInternal(ex, ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST, detail),
                headers, HttpStatus.BAD_REQUEST, request);
    }

    @Override
    protected ResponseEntity<Object> handleHttpMessageNotReadable(HttpMessageNotReadableException ex,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(HttpStatus.BAD_REQUEST,
                "The request could not be read. Check the selected options and dates.");
        return handleExceptionInternal(ex, problem, headers, HttpStatus.BAD_REQUEST, request);
    }

    private static String describe(FieldError error) {
        String label = LABELS.getOrDefault(error.getField(), error.getField());
        String code = error.getCode();
        if ("NotBlank".equals(code) || "NotNull".equals(code)) return label + " is required.";
        if ("Email".equals(code)) return "Enter a valid email address.";
        if ("Size".equals(code)) {
            try {
                Map<String, Object> attributes = error.unwrap(ConstraintViolation.class)
                        .getConstraintDescriptor().getAttributes();
                int min = ((Number) attributes.get("min")).intValue();
                int max = ((Number) attributes.get("max")).intValue();
                return min > 0 ? label + " must be " + min + " to " + max + " characters."
                        : label + " must be at most " + max + " characters.";
            } catch (RuntimeException ignored) {
                return label + " has an invalid length.";
            }
        }
        return label + " is invalid.";
    }
}
