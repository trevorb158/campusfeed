package com.campusfeed.api.staff;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/staff/password-resets")
public class PasswordResetController {
    public record ResetRequest(@NotBlank @Size(min = 8, max = 72) String password) {}
    private final PasswordResetService service;

    public PasswordResetController(PasswordResetService service) { this.service = service; }

    @GetMapping("/accounts")
    public List<PasswordResetService.Account> search(@AuthenticationPrincipal Jwt jwt, @RequestParam String query) {
        return service.search(Long.valueOf(jwt.getSubject()), query);
    }

    @PostMapping("/accounts/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void reset(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id, @Valid @RequestBody ResetRequest request) {
        service.reset(Long.valueOf(jwt.getSubject()), id, request.password());
    }
}
