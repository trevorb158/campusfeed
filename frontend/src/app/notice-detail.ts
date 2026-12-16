import { DatePipe } from '@angular/common';
import { AfterViewInit, Component, ElementRef, ViewChild, input, output } from '@angular/core';
import { FeedItem } from './notice';
import { NoticePhoto } from './notice-photo';

@Component({
  selector: 'app-notice-detail',
  imports: [DatePipe, NoticePhoto],
  template: `
    <dialog #dialog class="notice-dialog" aria-labelledby="detail-title" (close)="closed.emit()">
      <div class="detail-header">
        <p>{{ notice().office || 'College administration' }} · {{ notice().publishedAt | date:'d MMM y, HH:mm' }}</p>
        <button type="button" class="secondary-button" (click)="dialog.close()">Close</button>
      </div>
      <h2 id="detail-title">{{ notice().title }}</h2>
      <p class="detail-body">{{ notice().body }}</p>
      @if (notice().photoPresent) { <app-notice-photo [postId]="notice().id" [alt]="'Image for ' + notice().title" [fullSize]="true" /> }
      @if (notice().expiresAt) { <p class="announcement-meta">Available until {{ notice().expiresAt | date:'d MMM y, HH:mm' }}</p> }
    </dialog>
  `,
})
export class NoticeDetail implements AfterViewInit {
  readonly notice = input.required<FeedItem>();
  readonly closed = output<void>();
  @ViewChild('dialog') private dialog!: ElementRef<HTMLDialogElement>;
  ngAfterViewInit(): void { this.dialog.nativeElement.showModal(); }
}
