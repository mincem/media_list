class DetailView {
  constructor() {
    this.mediaSeries = null;
    this.viewURL = null;
    this.$modal = $('#details-modal');
  }

  register(mediaSeries, viewURL) {
    this.mediaSeries = mediaSeries;
    this.viewURL = viewURL;
  }

  render() {
    if (!this.mediaSeries || !this.viewURL) return;
    $.ajax({
      url: this.viewURL,
      type: 'get',
      dataType: 'html',
      success: (htmlData) => {
        this.display(htmlData);
      }
    });
  }

  showLoadingAnimation(button) {
    let loadingAnimation = button.cloneNode(true);
    loadingAnimation.disabled = true;
    loadingAnimation.classList.add('loading-button');
    loadingAnimation.innerHTML = '<div class="spinner-border" role="status"></div>';
    button.style.display = 'none';
    button.insertAdjacentElement('afterend', loadingAnimation);
  }

  hideLoadingAnimation($button) {
    $button
      .show()
      .siblings('.loading-button').remove();
  }

  display(htmlData) {
    this.$modal.find('.modal-content').html(htmlData);
    bootstrap.Modal.getOrCreateInstance(this.$modal[0]).show();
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
    let $interestForm = this.$modal.find('.media-interest-form');
    new RangeField($interestForm);
    this.$modal.find('.media-interest').click(() => {
      $interestForm.css('display', 'flex');
    });
    $interestForm.submit((event) => {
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
    $.ajax({
      url: button.dataset.url,
      type: 'POST',
      dataType: 'html',
      data: [{
        name: 'csrfmiddlewaretoken',
        value: getCookie('csrftoken')
      }],
      success: (htmlData) => {
        this.display(htmlData);
      },
      error: (xhr) => {
        this.hideLoadingAnimation($(button));
        const isPlainText = (xhr.getResponseHeader('Content-Type') || '').startsWith('text/plain');
        alert(isPlainText && xhr.responseText ? `${errorMessage}\n${xhr.responseText}` : errorMessage);
      }
    });
  }

  swapTitles(event) {
    $.ajax({
      url: event.currentTarget.dataset.url,
      type: 'get',
      dataType: 'html',
      success: (htmlData) => {
        this.display(htmlData);
      }
    });
  }

  editTitle(event, titleField) {
    $.ajax({
      url: event.currentTarget.dataset.url,
      type: 'POST',
      dataType: 'html',
      data: [
        {
          name: 'csrfmiddlewaretoken',
          value: getCookie('csrftoken')
        },
        {
          name: titleField,
          value: event.currentTarget.dataset.title
        },
      ],
      success: (htmlData) => {
        this.display(htmlData);
      }
    });
  }

  editMainTitle(event) {
    this.editTitle(event, 'title');
  }

  editAlternateTitle(event) {
    this.editTitle(event, 'alternate_title');
  }

  updateInterest(event) {
    event.preventDefault();
    let $form = $(event.target);
    $.ajax({
      url: event.target.dataset.url,
      type: 'post',
      dataType: 'html',
      data: $form.serializeArray().concat([{
        name: 'csrfmiddlewaretoken',
        value: getCookie('csrftoken')
      }]),
      success: (htmlData) => {
        this.display(htmlData);
      }
    });
  }
}

function renderDetailView(id, viewURL) {
  let series_id = Number.isInteger(id) ? id : $(this).data('series-id');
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
