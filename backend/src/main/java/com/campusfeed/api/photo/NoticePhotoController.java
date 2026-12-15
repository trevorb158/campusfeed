package com.campusfeed.api.photo;

import org.springframework.http.CacheControl;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

@RestController
public class NoticePhotoController {
    private final NoticePhotoService service;

    public NoticePhotoController(NoticePhotoService service) { this.service = service; }

    @PutMapping(value = "/api/staff/notices/{id}/photo", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ResponseEntity<Void> upload(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id,
                                        @RequestPart("file") MultipartFile file) {
        service.upload(Long.valueOf(jwt.getSubject()), id, file);
        return ResponseEntity.noContent().build();
    }

    @DeleteMapping("/api/staff/notices/{id}/photo")
    public ResponseEntity<Void> remove(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id) {
        service.remove(Long.valueOf(jwt.getSubject()), id);
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/api/staff/notices/{id}/photo")
    public ResponseEntity<byte[]> staff(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id) {
        return image(service.staffPhoto(Long.valueOf(jwt.getSubject()), id));
    }

    @GetMapping("/api/students/me/feed/{id}/photo")
    public ResponseEntity<byte[]> student(@AuthenticationPrincipal Jwt jwt, @PathVariable Long id) {
        return image(service.studentPhoto(Long.valueOf(jwt.getSubject()), id));
    }

    private ResponseEntity<byte[]> image(byte[] bytes) {
        return ResponseEntity.ok().contentType(MediaType.IMAGE_JPEG)
                .cacheControl(CacheControl.noStore()).header("X-Content-Type-Options", "nosniff").body(bytes);
    }
}
