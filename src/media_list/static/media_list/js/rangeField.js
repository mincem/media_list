class RangeField {
  constructor(element) {
    this.rangeInput = element.querySelector('.range-input');
    this.valueOutput = element.querySelector('.value-output');
    this.syncValueOutput();
    this.rangeInput.addEventListener('input', () => {
      this.syncValueOutput();
    });
  }

  syncValueOutput() {
    this.valueOutput.value = this.rangeInput.value;
  }
}
