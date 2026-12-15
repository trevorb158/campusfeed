package com.campusfeed.api.photo;

import com.campusfeed.api.domain.AccountRole;
import com.campusfeed.api.domain.Post;
import com.campusfeed.api.domain.PostPhoto;
import com.campusfeed.api.domain.PostStatus;
import com.campusfeed.api.feed.FeedService;
import com.campusfeed.api.repository.PostPhotoRepository;
import com.campusfeed.api.repository.PostRepository;
import com.campusfeed.api.repository.UserAccountRepository;
import java.awt.Color;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.Locale;
import javax.imageio.ImageIO;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

@Service
public class NoticePhotoService {
    private final UserAccountRepository users;
    private final PostRepository posts;
    private final PostPhotoRepository photos;
    private final FeedService feed;

    public NoticePhotoService(UserAccountRepository users, PostRepository posts,
                              PostPhotoRepository photos, FeedService feed) {
        this.users = users;
        this.posts = posts;
        this.photos = photos;
        this.feed = feed;
    }

    private Post owned(Long accountId, Long postId, boolean draftRequired) {
        var user = users.findByIdAndEnabledTrue(accountId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Account unavailable"));
        if (user.getRole() == AccountRole.STUDENT)
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Staff access required");
        Post post = posts.findLockedById(postId)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "Notice not found"));
        if (!post.getAuthor().getId().equals(accountId))
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Only the author can manage this photo");
        if (draftRequired && post.getStatus() != PostStatus.DRAFT)
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Only draft photos can be changed");
        return post;
    }

    @Transactional
    public void upload(Long accountId, Long postId, MultipartFile file) {
        Post post = owned(accountId, postId, true);
        byte[] content = normalize(file);
        var photo = photos.findById(postId).orElseGet(() -> new PostPhoto(postId, content));
        photo.replace(content);
        photos.save(photo);
        post.setPhotoPresent(true);
    }

    @Transactional
    public void remove(Long accountId, Long postId) {
        Post post = owned(accountId, postId, true);
        photos.findById(postId).ifPresent(photos::delete);
        post.setPhotoPresent(false);
    }

    @Transactional
    public byte[] staffPhoto(Long accountId, Long postId) {
        owned(accountId, postId, false);
        return content(postId);
    }

    @Transactional(readOnly = true)
    public byte[] studentPhoto(Long accountId, Long postId) {
        if (!feed.canReadPhoto(accountId, postId))
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Photo unavailable");
        return content(postId);
    }

    private byte[] content(Long postId) {
        return photos.findById(postId).orElseThrow(() ->
                new ResponseStatusException(HttpStatus.NOT_FOUND, "Photo unavailable")).getContent();
    }

    private byte[] normalize(MultipartFile file) {
        if (file.isEmpty() || file.getSize() > 5 * 1024 * 1024)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Choose a JPEG or PNG up to 5 MB");
        try (var stream = ImageIO.createImageInputStream(new ByteArrayInputStream(file.getBytes()))) {
            if (stream == null) throw new IOException("Invalid image");
            var readers = ImageIO.getImageReaders(stream);
            if (!readers.hasNext()) throw new IOException("Unsupported image");
            var reader = readers.next();
            try {
                String format = reader.getFormatName().toLowerCase(Locale.ROOT);
                if (!format.equals("jpeg") && !format.equals("jpg") && !format.equals("png"))
                    throw new IOException("Unsupported image");
                reader.setInput(stream, true, true);
                int width = reader.getWidth(0), height = reader.getHeight(0);
                if (width < 1 || height < 1 || width > 6000 || height > 6000 || (long) width * height > 16000000)
                    throw new IOException("Image dimensions exceed the limit");
                BufferedImage source = reader.read(0);
                BufferedImage rgb = new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB);
                var graphics = rgb.createGraphics();
                graphics.setColor(Color.WHITE);
                graphics.fillRect(0, 0, width, height);
                graphics.drawImage(source, 0, 0, null);
                graphics.dispose();
                var output = new ByteArrayOutputStream();
                if (!ImageIO.write(rgb, "jpeg", output)) throw new IOException("JPEG encoder unavailable");
                return output.toByteArray();
            } finally {
                reader.dispose();
            }
        } catch (IOException | RuntimeException ex) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST,
                    "Choose a valid JPEG or PNG within the image size limits");
        }
    }
}
