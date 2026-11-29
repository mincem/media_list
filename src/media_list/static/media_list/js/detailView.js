class DetailView {
  constructor() {
    this.mediaSeries = null;
    this.viewURL = null;
    this.modal = document.getElementById('details-modal');
  }

  register(mediaSeries, viewURL) {
    this.mediaSeries = mediaSeries;
    this.viewURL = viewURL;
  }

  render() {
    if (!this.mediaSeries || !this.viewURL) return;
    this.request(this.viewURL);
  }

  // Fetches HTML for the modal and displays it. Calls onError(response) if the request fails;
  // response is null when the server could not be reached.
  request(url, formData = null, onError = () => {}) {
    const options = formData ? {method: 'POST', body: formData} : {};
    fetch(url, options)
      .then((response) => {
        if (!response.ok) return onError(response);
        return response.text().then((htmlData) => this.display(htmlData));
      })
      .catch(() => onError(null));
  }

  withCSRFToken(formData = new FormData()) {
    formData.append('csrfmiddlewaretoken', getCookie('csrftoken'));
    return formData;
  }

  showLoadingAnimation(button) {
    let loadingAnimation = button.cloneNode(true);
    loadingAnimation.disabled = true;
    loadingAnimation.classList.add('loading-button');
    loadingAnimation.innerHTML = '<div class="spinner-border" role="status"></div>';
    button.style.display = 'none';
    button.insertAdjacentElement('afterend', loadingAnimation);
  }

  hideLoadingAnimation(button) {
    button.style.display = '';
    button.parentElement.querySelectorAll(':scope > .loading-button').forEach((element) => element.remove());
  }

  display(htmlData) {
    this.modal.querySelector('.modal-content').innerHTML = htmlData;
    bootstrap.Modal.getOrCreateInstance(this.modal).show();
    this.displayInterestForm();
    const findBakaIDButton = document.getElementById('action-find-external-id');
    findBakaIDButton && findBakaIDButton.addEventListener('click', (event) => {
      this.findExternalID(event);
    });
    const getBakaDataButton = document.getElementById('action-get-baka-data');
    getBakaDataButton && getBakaDataButton.addEventListener('click', (event) => {
      this.getBakaData(event);
    });
    const swapTitlesButton = document.getElementById('action-swap-titles');
    swapTitlesButton && swapTitlesButton.addEventListener('click', (event) => {
      this.swapTitles(event);
    });
    const editTitleButton = document.getElementById('action-edit-title');
    editTitleButton && editTitleButton.addEventListener('click', (event) => {
      this.editMainTitle(event);
    });
    const editAlternateTitleButton = document.getElementById('action-edit-alternate-title');
    editAlternateTitleButton && editAlternateTitleButton.addEventListener('click', (event) => {
      this.editAlternateTitle(event);
    });
  }

  displayInterestForm() {
    const interestForm = this.modal.querySelector('.media-interest-form');
    new RangeField(interestForm);
    this.modal.querySelector('.media-interest').addEventListener('click', () => {
      interestForm.style.display = 'flex';
    });
    interestForm.addEventListener('submit', (event) => {
      this.updateInterest(event);
    });
  }

  findExternalID(event) {
    this.postExternalAction(event.currentTarget, "Error finding ID!");
  }

  getBakaData(event) {
    this.postExternalAction(event.currentTarget, "Error retrieving data!");
  }

  postExternalAction(button, errorMessage) {
    this.showLoadingAnimation(button);
    this.request(button.dataset.url, this.withCSRFToken(), async (response) => {
      this.hideLoadingAnimation(button);
      const isPlainText = response && (response.headers.get('Content-Type') || '').startsWith('text/plain');
      const responseText = isPlainText ? await response.text() : '';
      alert(responseText ? `${errorMessage}\n${responseText}` : errorMessage);
    });
  }

  swapTitles(event) {
    this.request(event.currentTarget.dataset.url);
  }

  editTitle(event, titleField) {
    const button = event.currentTarget;
    const formData = new FormData();
    formData.append(titleField, button.dataset.title);
    this.request(button.dataset.url, this.withCSRFToken(formData));
  }

  editMainTitle(event) {
    this.editTitle(event, 'title');
  }

  editAlternateTitle(event) {
    this.editTitle(event, 'alternate_title');
  }

  updateInterest(event) {
    event.preventDefault();
    const form = event.target;
    this.request(form.dataset.url, this.withCSRFToken(new FormData(form)));
  }
}

function renderDetailView(id, viewURL) {
  let series_id = Number.isInteger(id) ? id : Number(this.dataset.seriesId);
  let series = new MediaSeries(series_id);
  let url = viewURL || this.dataset.url;
  document.detailView.register(series, url);
  document.detailView.render();
}

class MediaSeries {
  constructor(id) {
    this.id = id;
  }
}
