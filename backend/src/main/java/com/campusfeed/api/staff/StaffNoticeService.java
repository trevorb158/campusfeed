package com.campusfeed.api.staff;

import com.campusfeed.api.domain.*;
import com.campusfeed.api.repository.*;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Locale;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class StaffNoticeService {
    private final UserAccountRepository users;
    private final PostRepository posts;
    private final DepartmentRepository departments;
    private final StudyLevelRepository levels;
    private final AutomaticAudienceService automatic;

    public StaffNoticeService(UserAccountRepository users, PostRepository posts,
                              DepartmentRepository departments, StudyLevelRepository levels,
                              AutomaticAudienceService automatic) {
        this.users = users;
        this.posts = posts;
        this.departments = departments;
        this.levels = levels;
        this.automatic = automatic;
    }

    @Transactional(readOnly = true)
    public List<NoticeResponse> list(Long accountId) {
        UserAccount author = staff(accountId);
        return posts.findByAuthor(author.getId()).stream().map(NoticeResponse::from).toList();
    }

    @Transactional
    public NoticeResponse create(Long accountId, NoticeRequest request) {
        UserAccount author = staff(accountId);
        Post post = Post.draft(author);
        revise(post, author, request);
        return NoticeResponse.from(posts.save(post));
    }

    @Transactional
    public NoticeResponse update(Long accountId, Long postId, NoticeRequest request) {
        UserAccount author = staff(accountId);
        Post post = ownedPost(author, postId);
        requireDraft(post);
        revise(post, author, request);
        return NoticeResponse.from(post);
    }

    @Transactional
    public NoticeResponse publish(Long accountId, Long postId) {
        UserAccount author = staff(accountId);
        Post post = ownedPost(author, postId);
        requireDraft(post);
        LocalDateTime now = LocalDateTime.now();
        if (post.getExpiresAt() != null && !post.getExpiresAt().isAfter(now)) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Expiry must be in the future");
        }
        if (post.getAudienceMode() == AudienceMode.AUTO) {
            var selection = automatic.resolve(post.getTitle(), post.getBody());
            Department department = selection.department();
            if (author.getRole() == AccountRole.DEPT_ADMIN && department == null) department = author.getDepartment();
            checkScope(author, department);
            post.revise(post.getTitle(), post.getBody(), post.getType(), department, selection.level(),
                    selection.category(), selection.gender(), selection.residence(), selection.loanStatus(), post.getExpiresAt());
        }
        checkScope(author, post.getTargetDepartment());
        post.publish(now);
        return NoticeResponse.from(post);
    }

    @Transactional
    public NoticeResponse archive(Long accountId, Long postId) {
        UserAccount author = staff(accountId);
        Post post = ownedPost(author, postId);
        if (post.getStatus() == PostStatus.ARCHIVED) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Notice is already archived");
        }
        post.archive(LocalDateTime.now());
        return NoticeResponse.from(post);
    }

    private void revise(Post post, UserAccount author, NoticeRequest request) {
        AudienceMode mode = request.audienceMode() == null ? AudienceMode.MANUAL : request.audienceMode();
        if (mode == AudienceMode.AUTO) {
            if (request.departmentId() != null || request.levelCode() != null || request.category() != null
                    || request.gender() != null || request.residence() != null || request.loanStatus() != null) {
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Choose automatic or manual audience selection");
            }
            Department scope = author.getRole() == AccountRole.DEPT_ADMIN ? author.getDepartment() : null;
            checkScope(author, scope);
            post.revise(request.title().trim(), request.body().trim(), request.type(), scope, null, null,
                    null, null, null, request.expiresAt());
            post.setAudienceMode(mode);
            return;
        }
        AudienceChoices.validate(request.gender(), request.loanStatus(), false);
        Department department = request.departmentId() == null ? null : departments.findById(request.departmentId())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown department"));
        checkScope(author, department);
        String code = request.levelCode() == null ? "" : request.levelCode().trim().toUpperCase(Locale.ROOT);
        if (!code.isEmpty() && request.category() != null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Choose a level or a study category");
        }
        StudyLevel level = code.isEmpty() ? null : levels.findByCode(code)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.BAD_REQUEST, "Unknown study level"));
        post.revise(request.title().trim(), request.body().trim(), request.type(), department, level,
                request.category(), request.gender(), request.residence(), request.loanStatus(), request.expiresAt());
        post.setAudienceMode(mode);
    }

    private UserAccount staff(Long accountId) {
        UserAccount account = users.findByIdAndEnabledTrue(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account unavailable"));
        if (account.getRole() == AccountRole.STUDENT) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Staff access required");
        }
        return account;
    }

    private void checkScope(UserAccount author, Department target) {
        if (author.getRole() == AccountRole.DEPT_ADMIN && (author.getDepartment() == null || target == null
                || !author.getDepartment().getId().equals(target.getId()))) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Department admins must target their own department");
        }
    }

    private Post ownedPost(UserAccount author, Long id) {
        Post post = posts.findLockedById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Notice not found"));
        if (!post.getAuthor().getId().equals(author.getId())) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Only the author can manage this notice");
        }
        return post;
    }

    private void requireDraft(Post post) {
        if (post.getStatus() != PostStatus.DRAFT) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Only drafts can be edited or published");
        }
    }
}
