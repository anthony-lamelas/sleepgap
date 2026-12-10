// Set the theme before first paint (no flash). A file, not inline, so the CSP needs no script hashes.
(function(){var t;try{t=localStorage.getItem('wyws-theme')}catch(e){}if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';document.documentElement.setAttribute('data-theme',t)})()
