import { Component } from 'react';

/** If a page crashes while rendering, show a short message with a way back instead of a blank screen. */
export default class ErrorBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <main className="band band-paper" role="alert" style={{ padding: '120px 20px', textAlign: 'center' }}>
        <h1 style={{ fontSize: 36, letterSpacing: '-0.04em', fontWeight: 400 }}>Something went wrong on this page.</h1>
        <p style={{ marginTop: 16 }}>
          <a href="/" style={{ borderBottom: '1px solid currentColor' }}>Go back to the home page</a>
        </p>
      </main>
    );
  }
}
