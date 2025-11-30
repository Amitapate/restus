const ContactSection = () => {
  const handleScrollToSection = (e, sectionId) => {
    e.preventDefault();
    const target = document.querySelector(sectionId);
    if (target) {
      const headerOffset = 80;
      const elementPosition = target.getBoundingClientRect().top;
      const offsetPosition = elementPosition + window.pageYOffset - headerOffset;
      
      window.scrollTo({
        top: offsetPosition,
        behavior: 'smooth'
      });
    }
  };

  return (
    <section className="py-16 sm:py-24 bg-background-dark border-t border-gray-800">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-12 md:gap-16">
          <div className="space-y-4">
            <h3 className="text-2xl font-bold text-white">Contact & Support</h3>
            <p className="text-gray-400">Have questions? We're here to help. Reach out to our team for any inquiries.</p>
            <div className="space-y-3">
              <div>
                <h4 className="font-semibold text-gray-200">Enterprise Sales</h4>
                <p className="text-gray-400 text-sm">For B2B sales and Enterprise plan inquiries.</p>
                <a className="text-accent-safe hover:text-primary transition-colors" href="mailto:sales@restus.com">sales@restus.com</a>
              </div>
              <div>
                <h4 className="font-semibold text-gray-200">API Support</h4>
                <p className="text-gray-400 text-sm">For technical questions and API key support.</p>
                <a className="text-accent-safe hover:text-primary transition-colors" href="mailto:support@restus.com">support@restus.com</a>
              </div>
            </div>
          </div>
          <div className="space-y-4">
            <h3 className="text-2xl font-bold text-white">Quick Links</h3>
            <p className="text-gray-400">Navigate to key sections of our platform.</p>
            <ul className="space-y-2 text-gray-300">
              <li className="flex items-center gap-2">
                <svg className="h-5 w-5 text-accent-safe" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2"></path>
                </svg>
                <a className="hover:text-primary transition-colors" href="#product" onClick={(e) => handleScrollToSection(e, '#product')}>Product Features</a>
              </li>
              <li className="flex items-center gap-2">
                <svg className="h-5 w-5 text-accent-safe" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2"></path>
                </svg>
                <a className="hover:text-primary transition-colors" href="#security" onClick={(e) => handleScrollToSection(e, '#security')}>Security & Trust</a>
              </li>
              <li className="flex items-center gap-2">
                <svg className="h-5 w-5 text-accent-safe" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" strokeLinecap="round" strokeLinejoin="round" strokeWidth="2"></path>
                </svg>
                <a className="hover:text-primary transition-colors" href="#resources" onClick={(e) => handleScrollToSection(e, '#resources')}>Resources & Blog</a>
              </li>
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ContactSection;

