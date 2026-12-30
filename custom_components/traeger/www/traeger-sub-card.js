class TraegerSubCard extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (!this.content) {
      this.innerHTML = `
        <ha-card header="WebSocket Polling">
          <div class="card-content" id="output">Loading...</div>
        </ha-card>
      `;
      this.content = this.querySelector('#output');
      // Fetch immediately on first load
      //this._fetchData('112,60');
    }
  }

  connectedCallback() {
    // Poll every 60 seconds (60000 ms)
    //this._interval = setInterval(() => this._fetchData('112,60'), 60000);
  }

  disconnectedCallback() {
    // Clean up timer when card is removed from the DOM
    if (this._interval) {
      clearInterval(this._interval);
      this._interval = null;
      //this._fetchData('113');
    }
  }

  async _fetchData(cmd) {
    if (!this._hass) return;

    try {
      // Replace 'type' and parameters with your specific WebSocket command
      if (this.config.grill) {
        const response = await this._hass.callWS({
          type: 'traeger/send_command',
          cmd: cmd,
          grill: this.config.grill,
        });
        console.error('WebSocket resp:', response);
        this.content.innerHTML = `status: ${response.status}<br>unix time: ${response.time}<br>resp: ${response.resp}<br>Browser Time: ${new Date().toLocaleTimeString()}`;
      } else {
        this.content.innerHTML = `No Grill Defined`;
      }
    } catch (err) {
      console.error('WebSocket call failed:', err);
      this.content.innerHTML = `Error: ${err.message}`;
    }
  }

  setConfig(config) {
    this.config = config;
  }
}
customElements.define("traeger-sub-card", TraegerSubCard);