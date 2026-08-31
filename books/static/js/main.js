document.addEventListener('DOMContentLoaded', function () {
  // Quantity steppers on the cart page — submits the form after adjusting the
  // hidden/number input so the server always has the final source of truth.
  document.querySelectorAll('[data-qty-step]').forEach(function (button) {
    button.addEventListener('click', function () {
      var form = button.closest('form');
      var input = form.querySelector('input[name="quantity"]');
      var step = parseInt(button.getAttribute('data-qty-step'), 10);
      var max = parseInt(input.getAttribute('max') || '9999', 10);
      var newVal = Math.max(0, parseInt(input.value || '1', 10) + step);
      input.value = Math.min(newVal, max);
      form.submit();
    });
  });

  // Auto-dismiss success/info alerts after a few seconds.
  document.querySelectorAll('.alert-auto-dismiss').forEach(function (alert) {
    setTimeout(function () {
      alert.classList.remove('show');
      alert.classList.add('fade');
      setTimeout(function () { alert.remove(); }, 300);
    }, 4000);
  });

  // Star rating preview on review form
  var ratingSelect = document.querySelector('#id_rating');
  if (ratingSelect) {
    var preview = document.querySelector('[data-rating-preview]');
    var updatePreview = function () {
      var val = parseInt(ratingSelect.value || '0', 10);
      if (preview) {
        preview.textContent = '★'.repeat(val) + '☆'.repeat(5 - val);
      }
    };
    ratingSelect.addEventListener('change', updatePreview);
    updatePreview();
  }
});
