import { DatePipe } from '@angular/common';
import { Component, input, output } from '@angular/core';
import { FeedItem } from './notice';
import { NoticePhoto } from './notice-photo';

@Component({
  selector: 'app-notice-card',
  imports: [DatePipe, NoticePhoto],
  template: `
    <article class="announcement-row">
      <div class="announcement-copy">
        <p class="announcement-meta">{{ notice().office || 'College administration' }} · {{ notice().publishedAt | date:'d MMM y, HH:mm' }}</p>
        <h2><button type="button" class="title-link" aria-haspopup="dialog" (click)="opened.emit(notice())">{{ notice().title }}</button></h2>
        <p class="announcement-excerpt">{{ notice().body }}</p>
        <div class="announcement-actions">
          <span>{{ notice().type === 'NEWS' ? 'Announcement' : 'Advert' }}</span>
          <button type="button" [attr.aria-pressed]="saved()" (click)="save.emit(notice().id)">{{ saved() ? 'Saved' : 'Save' }}</button>
          <button type="button" (click)="copy.emit(notice())">Copy</button>
        </div>
      </div>
      @if (notice().photoPresent) {
        <button class="thumbnail-button" type="button" aria-haspopup="dialog" [attr.aria-label]="'Open ' + notice().title" (click)="opened.emit(notice())">
          <app-notice-photo [postId]="notice().id" alt="" [thumbnail]="true" />
        </button>
      }
    </article>
  `,
})
export class NoticeCard {
  readonly notice = input.required<FeedItem>();
  readonly saved = input(false);
  readonly opened = output<FeedItem>();
  readonly save = output<number>();
  readonly copy = output<FeedItem>();
}
