document.addEventListener('DOMContentLoaded', function() {
    // Yhteydenottolomakkeen käsittely
    const contactForm = document.getElementById('contactForm');
    
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            alert('Kiitos viestistäsi! Otamme yhteyttä mahdollisimman pian.');
            contactForm.reset();
        });
    }

    // Pehmeä skrollaus linkeille
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();

            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                window.scrollTo({
                    top: target.offsetTop - 60,
                    behavior: 'smooth'
                });
            }
        });
    });
});