// jsdom lacks these browser APIs; give them harmless stand-ins.
window.matchMedia ||= () => ({ matches: true, addEventListener() {}, removeEventListener() {} });  // reduced motion: reveal instantly
window.scrollTo = () => {};
Element.prototype.scrollIntoView ||= function scrollIntoView() {};
