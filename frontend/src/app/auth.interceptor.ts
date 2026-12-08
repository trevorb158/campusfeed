import { HttpInterceptorFn } from '@angular/common/http';

const TOKEN_KEY = 'campusfeed.access-token';

export const authInterceptor: HttpInterceptorFn = (request, next) => {
  if (typeof sessionStorage === 'undefined') return next(request);
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token || !request.url.startsWith('http://localhost:8080/api/')) return next(request);
  return next(request.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
};
