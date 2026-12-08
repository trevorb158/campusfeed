package com.campusfeed.api.domain;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import java.time.LocalDateTime;

@Entity
@Table(name = "posts")
public class Post {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "author_id", nullable = false)
    private UserAccount author;

    @Column(nullable = false, length = 180)
    private String title;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String body;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 12)
    private PostType type;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 12)
    private PostStatus status;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "target_department_id")
    private Department targetDepartment;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "target_level_id")
    private StudyLevel targetLevel;

    @Enumerated(EnumType.STRING)
    @Column(name = "target_category", length = 16)
    private StudyCategory targetCategory;

    @Enumerated(EnumType.STRING)
    @Column(name = "target_gender", length = 12)
    private Gender targetGender;

    @Enumerated(EnumType.STRING)
    @Column(name = "target_residence", length = 20)
    private ResidenceStatus targetResidence;

    @Column(name = "created_at", insertable = false, updatable = false)
    private LocalDateTime createdAt;

    @Column(name = "published_at")
    private LocalDateTime publishedAt;

    @Column(name = "expires_at")
    private LocalDateTime expiresAt;

    @Column(name = "archived_at")
    private LocalDateTime archivedAt;

    protected Post() {
    }

    public Long getId() { return id; }
    public UserAccount getAuthor() { return author; }
    public String getTitle() { return title; }
    public String getBody() { return body; }
    public PostType getType() { return type; }
    public PostStatus getStatus() { return status; }
    public Department getTargetDepartment() { return targetDepartment; }
    public StudyLevel getTargetLevel() { return targetLevel; }
    public StudyCategory getTargetCategory() { return targetCategory; }
    public Gender getTargetGender() { return targetGender; }
    public ResidenceStatus getTargetResidence() { return targetResidence; }
    public LocalDateTime getCreatedAt() { return createdAt; }
    public LocalDateTime getPublishedAt() { return publishedAt; }
    public LocalDateTime getExpiresAt() { return expiresAt; }
    public LocalDateTime getArchivedAt() { return archivedAt; }
}
