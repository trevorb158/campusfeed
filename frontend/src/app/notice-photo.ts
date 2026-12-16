import { API } from './api-path';
import { HttpClient } from '@angular/common/http';
import { AfterViewInit, Component, ElementRef, OnDestroy, inject, input, signal } from '@angular/core';

@Component({
  selector: 'app-notice-photo',
  template: `
    @if (url()) {
      @if (fullSize()) {
        <div class="full-image">
          <a [href]="url()" target="_blank" rel="noopener" aria-label="Open full image in a new tab"><img [src]="url()" [alt]="alt()"></a>
          <a class="image-link" [href]="url()" target="_blank" rel="noopener">View full image</a>
        </div>
      }
      @else { <img [src]="url()" [alt]="alt()" [class.thumbnail]="thumbnail()"> }
    }
    @else if (failed()) { <p class="photo-error">Photo could not be loaded.</p> }
    @else { <div class="photo-loading" role="status">Loading photo…</div> }
  `,
  styles: [`
    :host { display: block; }
    img { display: block; width: 100%; height: auto; object-fit: contain; border-radius: 6px; }
    img.thumbnail { width: 96px; height: 96px; object-fit: cover; }
    a { display: block; }
    .full-image img { max-height: 55vh; object-fit: contain; background: var(--surface-alt); }
    .image-link { display: inline-block; margin-top: 6px; font-size: 14px; font-weight: 700; }
    .photo-error, .photo-loading { color: var(--muted); font-size: 13px; }
    .photo-loading { min-height: 96px; display: grid; place-items: center; background: var(--surface-alt); border-radius: 6px; }
  `],
})
export class NoticePhoto implements AfterViewInit, OnDestroy {
  readonly postId = input.required<number>();
  readonly alt = input.required<string>();
  readonly staff = input(false);
  readonly thumbnail = input(false);
  readonly fullSize = input(false);
  protected readonly url = signal('');
  protected readonly failed = signal(false);
  private readonly http = inject(HttpClient);
  private readonly element = inject(ElementRef<HTMLElement>);
  private observer?: IntersectionObserver;
  private destroyed = false;

  ngAfterViewInit(): void {
    if (typeof IntersectionObserver === 'undefined') { this.load(); return; }
    this.observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        this.observer?.disconnect();
        this.load();
      }
    }, { rootMargin: '250px' });
    this.observer.observe(this.element.nativeElement);
  }

  private load(): void {
    const path = this.staff() ? 'staff/notices' : 'students/me/feed';
    this.http.get(`${API}/${path}/${this.postId()}/photo`, { responseType: 'blob' })
      .subscribe({
        next: blob => { if (!this.destroyed) this.url.set(URL.createObjectURL(blob)); },
        error: () => { if (!this.destroyed) this.failed.set(true); },
      });
  }

  ngOnDestroy(): void {
    this.destroyed = true;
    this.observer?.disconnect();
    if (this.url()) URL.revokeObjectURL(this.url());
  }
}
