package com.campusfeed.api.repository;

import com.campusfeed.api.domain.PostPhoto;
import org.springframework.data.jpa.repository.JpaRepository;

public interface PostPhotoRepository extends JpaRepository<PostPhoto, Long> {}
