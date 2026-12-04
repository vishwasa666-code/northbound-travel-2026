function useFallback(photo) {
  if (photo.dataset.fallback && photo.getAttribute('src') !== photo.dataset.fallback) {
    photo.src = photo.dataset.fallback;
  }
}

document.addEventListener('error', event => {
  if (event.target instanceof HTMLImageElement) useFallback(event.target);
}, true);
document.querySelectorAll('img[data-fallback]').forEach(photo => {
  if (photo.complete && !photo.naturalWidth) useFallback(photo);
});
