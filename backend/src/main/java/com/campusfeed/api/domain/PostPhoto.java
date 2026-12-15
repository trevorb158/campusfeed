package com.campusfeed.api.domain;

import jakarta.persistence.*;

@Entity
@Table(name = "post_photos")
public class PostPhoto {
    @Id
    @Column(name = "post_id")
    private Long postId;

    @Lob
    @Column(nullable = false, columnDefinition = "LONGBLOB")
    private byte[] content;

    protected PostPhoto() {}

    public PostPhoto(Long postId, byte[] content) {
        this.postId = postId;
        this.content = content;
    }

    public byte[] getContent() { return content; }
    public void replace(byte[] content) { this.content = content; }
}
