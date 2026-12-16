package com.campusfeed.api.staff;

import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/staff/accounts")
public class AccountManagementController {
    private final AccountManagementService service;
    public AccountManagementController(AccountManagementService service) { this.service = service; }

    @GetMapping
    public AccountManagementService.Accounts list(@AuthenticationPrincipal Jwt jwt,
            @RequestParam(defaultValue = "") String query, @RequestParam(defaultValue = "0") int page) {
        return service.list(Long.valueOf(jwt.getSubject()), query, page);
    }
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public AccountManagementService.Account create(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody ManagedAccountRequest request) {
        return service.save(Long.valueOf(jwt.getSubject()), null, request);
    }
    @PutMapping("/{id}")
    public AccountManagementService.Account update(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id,
                                                    @Valid @RequestBody ManagedAccountRequest request) {
        return service.save(Long.valueOf(jwt.getSubject()), id, request);
    }
}
