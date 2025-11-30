import { useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';

const ProductSection = () => {
  const sectionRef = useRef(null);

  useEffect(() => {
    // Intersection observer for animation
    const observerOptions = {
      threshold: 0.1,
      rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
        }
      });
    }, observerOptions);
    
    if (sectionRef.current) {
      const cards = sectionRef.current.querySelectorAll('.feature-card');
      cards.forEach(card => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
        observer.observe(card);
      });
    }

    return () => {
      observer.disconnect();
    };
  }, []);

  const handleCardHover = (e, isEntering) => {
    if (isEntering) {
      e.currentTarget.style.transform = 'translateY(-5px)';
      e.currentTarget.style.boxShadow = '0 20px 40px rgba(0,0,0,0.1)';
    } else {
      e.currentTarget.style.transform = 'translateY(0)';
      e.currentTarget.style.boxShadow = '';
    }
  };

  const handlePricingButton = (plan) => {
    if (plan.includes('Pro')) {
      window.location.href = '/register';
    } else if (plan.includes('Sales')) {
      // Could show a notification or open a contact form
      alert('Contacting sales team...');
    } else {
      window.location.href = '/register';
    }
  };

  return (
    <section id="product" ref={sectionRef} className="py-16 sm:py-24 bg-background-light dark:bg-background-dark">
      <div className="relative min-h-[50vh] flex items-center justify-center py-20 mb-16 overflow-hidden w-full">
        <div 
          className="absolute inset-0 bg-cover bg-center bg-no-repeat" 
          style={{
            backgroundImage: 'url("https://lh3.googleusercontent.com/aida-public/AB6AXuC_ieMx6lKDrtDFFA4HJJrWo0JE-ukGzk-jAzZmPybIlFMKcUTAesK7OStG_1c98Bua8G5mjkUzaqnZsuO94IfkuoYbUg1mGXjkz4kW2PHx7XmiMWXQtoXcVCmkGUGuuvaMRGj03T6lo5oEv-jGpHVHajxCSwoPiCRLdlissDhDBMy59LqEREQAUr0rhadqVyXimTi6DqXBjmhbJnXQMJvzbfXNftGyM3UhEkZDlnVdAoecEHNmmOhfzxsuokQyGfx1VHDpTMiwjB42")',
            backgroundSize: 'cover',
            backgroundPosition: 'center'
          }}
        ></div>
        <div className="absolute inset-0 bg-gradient-to-t from-background-dark via-background-dark/80 to-transparent"></div>
        <div className="relative z-10 text-center text-white flex flex-col items-center gap-6 max-w-3xl px-4 sm:px-6 lg:px-8 mx-auto">
          <h2 className="text-4xl md:text-6xl font-extrabold tracking-tighter">How Restus UI Works</h2>
          <p className="text-lg md:text-xl text-gray-200 dark:text-gray-300 max-w-2xl">
            Restus UI employs a multi-layered approach to detect and prevent phishing attacks, combining advanced AI/ML techniques with user-friendly extensions.
          </p>
        </div>
      </div>
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-12 lg:gap-16">
          <div className="grid lg:grid-cols-2 gap-8 lg:gap-16 items-center">
            <div className="flex flex-col gap-4">
              <span className="font-bold text-primary">AI/ML ENGINE</span>
              <h2 className="text-3xl md:text-4xl font-bold tracking-tight text-gray-900 dark:text-white">
                AI-Powered Backend Protection
              </h2>
              <p className="text-lg text-gray-600 dark:text-gray-400">
                Our backend utilizes a sophisticated AI/ML engine that analyzes various data points to identify potential phishing threats. This includes multi-modal analysis, examining URLs, email content, and user behavior patterns to detect anomalies and malicious intent.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">data_object</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Multi-Modal Analysis</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Analyzes URLs, email content, and user interactions to identify phishing attempts.</p>
              </div>
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">person_alert</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Behavioral Anomaly Detection</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Detects unusual user behavior patterns indicative of potential phishing attacks.</p>
              </div>
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30 sm:col-span-2"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">cloud_sync</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Real-time Threat Intelligence</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Leverages real-time threat intelligence feeds to stay ahead of emerging threats.</p>
              </div>
            </div>
          </div>
          <div className="grid lg:grid-cols-2 gap-8 lg:gap-16 items-center">
            <div className="flex flex-col gap-4 lg:order-2">
              <span className="font-bold text-primary">USER-FACING EXTENSIONS</span>
              <h2 className="text-3xl md:text-4xl font-bold tracking-tight text-gray-900 dark:text-white">
                Seamless Frontend Protection
              </h2>
              <p className="text-lg text-gray-600 dark:text-gray-400">
                Restus UI offers extensions for browsers, email clients, and mobile devices, providing seamless protection across all platforms. These extensions integrate directly into your workflow, alerting you to potential threats and guiding you towards safe online practices.
              </p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 lg:order-1">
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">language</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Browser Extension</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Blocks malicious websites and warns against suspicious links in real-time.</p>
              </div>
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">mail</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Email Extension</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Scans emails for phishing indicators and flags potentially harmful messages.</p>
              </div>
              <div 
                className="feature-card flex flex-col gap-4 rounded-xl p-6 bg-background-light dark:bg-primary/10 border border-primary/20 dark:border-primary/30 sm:col-span-2"
                onMouseEnter={(e) => handleCardHover(e, true)}
                onMouseLeave={(e) => handleCardHover(e, false)}
              >
                <span className="material-symbols-outlined text-primary text-3xl">devices</span>
                <h3 className="font-bold text-gray-900 dark:text-white">Mobile Protection</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Protects against phishing attempts on mobile devices, including malicious apps and links.</p>
              </div>
            </div>
          </div>
          <div className="flex flex-col gap-8">
            <div className="text-center flex flex-col gap-4">
              <span className="font-bold text-primary">FEATURE TIERS</span>
              <h2 className="text-3xl md:text-4xl font-bold tracking-tight text-gray-900 dark:text-white">
                Find the Right Plan for You
              </h2>
              <p className="text-lg text-gray-600 dark:text-gray-400 max-w-3xl mx-auto">
                Whether you're an individual, a small team, or a large enterprise, Restus UI has a plan tailored to your security needs.
              </p>
            </div>
            <div className="w-full overflow-x-auto">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-background-light dark:bg-background-dark">
                    <th className="p-4 font-bold text-lg text-gray-900 dark:text-white sticky left-0 bg-background-light dark:bg-background-dark">Features</th>
                    <th className="p-4 text-center">
                      <h3 className="text-lg font-bold text-gray-900 dark:text-white">Free Trial</h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">14 days</p>
                    </th>
                    <th className="p-4 text-center border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10">
                      <h3 className="text-lg font-bold text-primary">Pro</h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">Best for small teams</p>
                    </th>
                    <th className="p-4 text-center">
                      <h3 className="text-lg font-bold text-gray-900 dark:text-white">Enterprise</h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400">For large organizations</p>
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                  <tr className="bg-background-light dark:bg-background-dark">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-background-light dark:bg-background-dark">Concurrent Requests</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">1</td>
                    <td className="p-4 text-center text-primary font-medium border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10">10</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">Unlimited</td>
                  </tr>
                  <tr className="bg-gray-50 dark:bg-primary/5">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-gray-50 dark:bg-primary/5">ML Model Access</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">Standard Model</td>
                    <td className="p-4 text-center text-primary font-medium border-l border-r border-primary/30 bg-primary/10 dark:bg-primary/10">Advanced Model</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">Custom Model</td>
                  </tr>
                  <tr className="bg-background-light dark:bg-background-dark">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-background-light dark:bg-background-dark">API Rate Limits</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">100/hour</td>
                    <td className="p-4 text-center text-primary font-medium border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10">1,000/hour</td>
                    <td className="p-4 text-center text-gray-600 dark:text-gray-400">Custom</td>
                  </tr>
                  <tr className="bg-gray-50 dark:bg-primary/5">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-gray-50 dark:bg-primary/5">Browser Extension</td>
                    <td className="p-4 text-center text-primary"><span className="material-symbols-outlined">check_circle</span></td>
                    <td className="p-4 text-center text-primary border-l border-r border-primary/30 bg-primary/10 dark:bg-primary/10"><span className="material-symbols-outlined">check_circle</span></td>
                    <td className="p-4 text-center text-primary"><span className="material-symbols-outlined">check_circle</span></td>
                  </tr>
                  <tr className="bg-background-light dark:bg-background-dark">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-background-light dark:bg-background-dark">Email Extension</td>
                    <td className="p-4 text-center text-primary"><span className="material-symbols-outlined">check_circle</span></td>
                    <td className="p-4 text-center text-primary border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10"><span className="material-symbols-outlined">check_circle</span></td>
                    <td className="p-4 text-center text-primary"><span className="material-symbols-outlined">check_circle</span></td>
                  </tr>
                  <tr className="bg-gray-50 dark:bg-primary/5">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-gray-50 dark:bg-primary/5">Mobile Protection</td>
                    <td className="p-4 text-center text-gray-400 dark:text-gray-600"><span className="material-symbols-outlined">remove</span></td>
                    <td className="p-4 text-center text-primary border-l border-r border-primary/30 bg-primary/10 dark:bg-primary/10"><span className="material-symbols-outlined">check_circle</span></td>
                    <td className="p-4 text-center text-primary"><span className="material-symbols-outlined">check_circle</span></td>
                  </tr>
                  <tr className="bg-background-light dark:bg-background-dark">
                    <td className="p-4 font-medium text-gray-700 dark:text-gray-300 sticky left-0 bg-background-light dark:bg-background-dark">Priority Support</td>
                    <td className="p-4 text-center text-gray-400 dark:text-gray-600"><span className="material-symbols-outlined">remove</span></td>
                    <td className="p-4 text-center text-gray-400 dark:text-gray-600"><span className="material-symbols-outlined">remove</span></td>
                    <td className="p-4 text-center text-primary border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10"><span className="material-symbols-outlined">check_circle</span></td>
                  </tr>
                </tbody>
                <tfoot>
                  <tr className="bg-background-light dark:bg-background-dark">
                    <td className="p-4 sticky left-0 bg-background-light dark:bg-background-dark"></td>
                    <td className="p-4 text-center">
                      <button 
                        onClick={() => handlePricingButton('Start Trial')}
                        className="flex w-full cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary/20 dark:bg-primary/30 text-primary text-sm font-bold leading-normal tracking-wide hover:bg-primary/30 dark:hover:bg-primary/40 transition-colors"
                      >
                        <span className="truncate">Start Trial</span>
                      </button>
                    </td>
                    <td className="p-4 text-center border-l border-r border-primary/30 bg-primary/5 dark:bg-primary/10">
                      <button 
                        onClick={() => handlePricingButton('Choose Pro')}
                        className="flex w-full cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary text-white text-sm font-bold leading-normal tracking-wide hover:opacity-90 transition-opacity"
                      >
                        <span className="truncate">Choose Pro</span>
                      </button>
                    </td>
                    <td className="p-4 text-center">
                      <button 
                        onClick={() => handlePricingButton('Contact Sales')}
                        className="flex w-full cursor-pointer items-center justify-center overflow-hidden rounded-lg h-10 px-4 bg-primary/20 dark:bg-primary/30 text-primary text-sm font-bold leading-normal tracking-wide hover:bg-primary/30 dark:hover:bg-primary/40 transition-colors"
                      >
                        <span className="truncate">Contact Sales</span>
                      </button>
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ProductSection;

