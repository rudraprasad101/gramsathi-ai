// GramSathi Animations & Micro-interactions
// Using GSAP for performant animations and custom Magnetic Hover logic

document.addEventListener('DOMContentLoaded', () => {

    // 1. Magnetic Hover Magic
    const magneticElements = document.querySelectorAll('.card-editorial, .btn-primary, .logo');
    magneticElements.forEach(el => {
        el.addEventListener('mousemove', (e) => {
            const rect = el.getBoundingClientRect();
            const x = e.clientX - rect.left - rect.width / 2;
            const y = e.clientY - rect.top - rect.height / 2;
            
            // Standard magnetic pull
            gsap.to(el, { x: x * 0.15, y: y * 0.15, duration: 0.4, ease: "power2.out" });

            // Extra 3D Tilt for Logo specifically
            if (el.classList.contains('logo')) {
                const img = el.querySelector('img');
                const rotateX = (y / rect.height) * -20;
                const rotateY = (x / rect.width) * 20;
                gsap.to(img, { 
                    rotateX: rotateX, 
                    rotateY: rotateY, 
                    scale: 1.1,
                    filter: "drop-shadow(0 20px 30px rgba(0,0,0,0.2))",
                    duration: 0.5, 
                    ease: "power2.out" 
                });
            }
        });
        el.addEventListener('mouseleave', () => {
            gsap.to(el, { x: 0, y: 0, duration: 0.6, ease: "elastic.out(1, 0.3)" });
            if (el.classList.contains('logo')) {
                const img = el.querySelector('img');
                gsap.to(img, { rotateX: 0, rotateY: 0, scale: 1, filter: "drop-shadow(0 0 10px rgba(0,0,0,0.1))", duration: 0.8, ease: "elastic.out(1, 0.3)" });
            }
        });
    });

    // 1b. Periodic Logo Shimmer Trigger
    const logoContainer = document.querySelector('.logo');
    if (logoContainer) {
        setInterval(() => {
            logoContainer.classList.add('shimmering');
            setTimeout(() => logoContainer.classList.remove('shimmering'), 3000);
        }, 8000); // Shimmer every 8 seconds
    }

    // 2. GSAP with MatchMedia (respects prefers-reduced-motion)
    let mm = gsap.matchMedia();

    mm.add({
        reduceMotion: "(prefers-reduced-motion: reduce)",
        allowMotion: "(prefers-reduced-motion: no-preference)"
    }, (context) => {
        const { reduceMotion } = context.conditions;
        if (reduceMotion) {
            // In reduce-motion mode: make everything visible instantly
            gsap.set(['#nav-logo', '.hero h1', '.hero p', '.chat-panel', '.cards-layout'], { autoAlpha: 1 });
            return;
        }

        // 3. Cinematic Entrance (Homepage only)
        const logo = document.getElementById('nav-logo');
        const isHomePage = document.querySelector('.hero');

        if (logo && isHomePage) {

            // Hide elements BEFORE first paint so there's no flash
            gsap.set(logo, { autoAlpha: 0 });
            gsap.set('.nav-links, .lang-selector, .theme-btn', { autoAlpha: 0 }); 
            gsap.set('.hero h1, .hero h2', { autoAlpha: 0, y: 40 });
            gsap.set('.chat-panel, .cards-layout', { autoAlpha: 0, y: 40 });

            function initHomeAnimations() {
                const logoRect = logo.getBoundingClientRect();

                // Compute offset: from logo's current (navbar) position to viewport center
                const centerX = window.innerWidth  / 2 - logoRect.left - logoRect.width  / 2;
                const centerY = window.innerHeight / 2 - logoRect.top  - logoRect.height / 2;

                const tl = gsap.timeline();

                // Step 1: Logo appears with 3D reveal at screen center
                tl.fromTo(logo,
                    { autoAlpha: 0, scale: 0.5, rotateX: -45, x: centerX, y: centerY },
                    { autoAlpha: 1, scale: 1.8, rotateX: 0, x: centerX, y: centerY,
                      duration: 1.2, ease: "back.out(1.7)" }
                );

                // Step 2: Floating hold at center
                tl.to(logo, {
                    y: centerY - 20, 
                    duration: 1.5, 
                    yoyo: true, 
                    repeat: 1, 
                    ease: "sine.inOut"
                });

                // Step 3: Fly to navbar corner
                tl.to(logo, {
                    x: 0, y: 0, scale: 1,
                    duration: 1.5, ease: "power4.inOut"
                });

                // Step 4: Hero headline & subtext slide up (triggered after logo flies to corner)
                tl.to('.hero h1, .hero h2', {
                    autoAlpha: 1, y: 0,
                    duration: 0.8, stagger: 0.15,
                    ease: "power3.out"
                }, "-=0.3");

                // Step 5: Reveal Navbar Controls
                tl.to('.nav-links, .lang-selector, .theme-btn', {
                    autoAlpha: 1,
                    duration: 0.5,
                    ease: "power2.out"
                }, "-=0.5");

                // Step 3: AI chat panel + cards grid fade/slide up
                tl.to('.chat-panel, .cards-layout', {
                    autoAlpha: 1, y: 0,
                    duration: 0.8, stagger: 0.2,
                    ease: "power2.out"
                }, "-=0.4");
            }

            // Wait for image to load so getBoundingClientRect dimensions are accurate
            if (logo.complete && logo.naturalWidth > 0) {
                initHomeAnimations();
            } else {
                logo.addEventListener('load', initHomeAnimations, { once: true });
            }

        } else {
            // Standard entry animation for all other pages
            gsap.from('.panel, .card-editorial', {
                y: 30, autoAlpha: 0,
                duration: 0.6, stagger: 0.1,
                ease: "power2.out", delay: 0.15
            });
        }

        // Stepper Animation (Apply Page)
        const steps = document.querySelectorAll('.step-indicator');
        if (steps.length > 0) {
            gsap.from(steps, {
                y: -10, autoAlpha: 0,
                duration: 0.5, stagger: 0.1,
                ease: "power2.out", delay: 0.1
            });
        }

        // Scroll Arrow Indicator
        const arrow = document.getElementById('scroll-arrow');
        if (arrow) {
            const arrowDelay = isHomePage ? 3.2 : 1.0;

            // Reveal after animation completes
            gsap.to(arrow, { autoAlpha: 1, delay: arrowDelay, duration: 0.8 });

            // Infinite subtle bounce
            gsap.to(arrow, {
                y: 12, repeat: -1, yoyo: true,
                ease: "sine.inOut", duration: 0.9,
                delay: arrowDelay
            });

            // Hide when user scrolls past fold
            window.addEventListener('scroll', () => {
                if (window.scrollY > 60) {
                    gsap.to(arrow, { autoAlpha: 0, duration: 0.3, overwrite: "auto" });
                } else {
                    gsap.to(arrow, { autoAlpha: 1, duration: 0.3, overwrite: "auto" });
                }
            }, { passive: true });
        }

        // 4. Interactive Background Glow
        const glow = document.createElement('div');
        glow.className = 'bg-cursor-glow';
        document.body.appendChild(glow);

        window.addEventListener('mousemove', (e) => {
            gsap.to(glow, {
                x: e.clientX,
                y: e.clientY,
                duration: 0.8,
                ease: "power2.out",
                overwrite: "auto"
            });
        });

    });

});
