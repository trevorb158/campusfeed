package com.campusfeed.api.staff;

import jakarta.validation.Valid;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/staff/notices")
public class StaffNoticeController {
    private final StaffNoticeService service;

    public StaffNoticeController(StaffNoticeService service) {
        this.service = service;
    }

    @GetMapping
    public List<NoticeResponse> list(@AuthenticationPrincipal Jwt jwt) {
        return service.list(accountId(jwt));
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public NoticeResponse create(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody NoticeRequest request) {
        return service.create(accountId(jwt), request);
    }

    @PutMapping("/{id}")
    public NoticeResponse update(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id,
                                 @Valid @RequestBody NoticeRequest request) {
        return service.update(accountId(jwt), id, request);
    }

    @PostMapping("/{id}/publish")
    public NoticeResponse publish(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id) {
        return service.publish(accountId(jwt), id);
    }

    @PostMapping("/{id}/archive")
    public NoticeResponse archive(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id) {
        return service.archive(accountId(jwt), id);
    }

    private Long accountId(Jwt jwt) { return Long.valueOf(jwt.getSubject()); }
}
