ALTER TABLE posts ADD COLUMN photo_present BOOLEAN NOT NULL DEFAULT FALSE;

CREATE TABLE post_photos (
    post_id BIGINT NOT NULL,
    content LONGBLOB NOT NULL,
    PRIMARY KEY (post_id),
    CONSTRAINT fk_post_photos_post FOREIGN KEY (post_id) REFERENCES posts (id) ON DELETE CASCADE
) ENGINE=InnoDB;
