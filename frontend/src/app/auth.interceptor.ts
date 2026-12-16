import { HttpErrorResponse, HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { catchError, throwError } from 'rxjs';
import { SessionExpiry } from './session-expiry';
import { API } from './api-path';

const TOKEN_KEY = 'campusfeed.access-token';
// Public routes must not carry a token: the API rejects an expired token even on open routes.
const PUBLIC_PATHS = ['auth/login', 'auth/register', 'meta/'];

export const authInterceptor: HttpInterceptorFn = (request, next) => {
  if (typeof sessionStorage === 'undefined') return next(request);
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token || !request.url.startsWith(API + '/') || PUBLIC_PATHS.some(path => request.url.startsWith(API + '/' + path))) {
    return next(request);
  }
  const sessionExpiry = inject(SessionExpiry);
  return next(request.clone({ setHeaders: { Authorization: `Bearer ${token}` } })).pipe(
    catchError((error: unknown) => {
      if (error instanceof HttpErrorResponse && error.status === 401) sessionExpiry.expired.set(true);
      return throwError(() => error);
    }),
  );
};
