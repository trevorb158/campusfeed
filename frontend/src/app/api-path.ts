// Requests stay on the frontend origin. The development server proxies /api
// to Spring Boot, and deployed hosts should route /api to the backend.
export const API = '/api';
