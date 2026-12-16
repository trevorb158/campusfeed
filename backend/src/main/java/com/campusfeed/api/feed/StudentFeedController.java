package com.campusfeed.api.feed;

import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.PostType;
import java.time.LocalDateTime;
import java.util.List;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Slice;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/students/me/feed")
public class StudentFeedController {
    private final FeedService feedService;

    public StudentFeedController(FeedService feedService) {
        this.feedService = feedService;
    }

    @GetMapping
    public FeedPage get(@AuthenticationPrincipal Jwt jwt,
                        @RequestParam(defaultValue = "0") int page) {
        if (page < 0 || page > 100000) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.BAD_REQUEST, "Invalid page");
        }
        Slice<Post> posts = feedService.forStudent(Long.valueOf(jwt.getSubject()), PageRequest.of(page, 20));
        return new FeedPage(posts.getContent().stream().map(FeedItem::from).toList(), posts.hasNext());
    }

    public record FeedPage(List<FeedItem> items, boolean hasNext) {}

    public record FeedItem(Long id, String title, String body, PostType type, String publisher, String office,
                           LocalDateTime publishedAt, LocalDateTime expiresAt, String audience, boolean photoPresent) {
        static FeedItem from(Post post) {
            boolean unrestricted = post.getTargetDepartment() == null && post.getTargetLevel() == null
                    && post.getTargetCategory() == null && post.getTargetGender() == null
                    && post.getTargetResidence() == null && post.getTargetLoanStatus() == null;
            var author = post.getAuthor();
            String office = author.getOfficeName() != null && !author.getOfficeName().isBlank()
                    ? author.getOfficeName()
                    : author.getDepartment() != null ? author.getDepartment().getName() : "College administration";
            return new FeedItem(post.getId(), post.getTitle(), post.getBody(), post.getType(),
                    author.getFullName(), office, post.getPublishedAt(), post.getExpiresAt(),
                    unrestricted ? "All students" : "Targeted notice", post.isPhotoPresent());
        }
    }
}
