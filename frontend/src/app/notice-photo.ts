import { API } from './api-path';
import { HttpClient } from '@angular/common/http';
import { AfterViewInit, Component, ElementRef, OnDestroy, inject, input, signal } from '@angular/core';

@Component({
  selector: 'app-notice-photo',
  template: `
    @if (url()) { <img [src]="url()" [alt]="alt()"> }
    @else if (failed()) { <p class="photo-error">Photo could not be loaded.</p> }
    @else { <div class="photo-loading" role="status">Loading photo…</div> }
  `,
  styles: [`
    :host { display: block; }
    img { display: block; width: 100%; max-height: 420px; object-fit: contain; background: var(--deep); border-radius: 12px; }
    .photo-error, .photo-loading { color: var(--muted); font-size: 13px; }
    .photo-loading { min-height: 100px; display: grid; place-items: center; background: var(--deep); border-radius: 12px; }
  `],
})
export class NoticePhoto implements AfterViewInit, OnDestroy {
  readonly postId = input.required<number>();
  readonly alt = input.required<string>();
  readonly staff = input(false);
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
