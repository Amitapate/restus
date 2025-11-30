import { useEffect, useRef } from 'react';

const Hero = () => {
  const headlineRef = useRef(null);

  useEffect(() => {
    // Typing effect for main headline
    if (headlineRef.current) {
      const originalText = headlineRef.current.textContent;
      headlineRef.current.textContent = '';
      let i = 0;
      
      const typeWriter = () => {
        if (i < originalText.length && headlineRef.current) {
          headlineRef.current.textContent += originalText.charAt(i);
          i++;
          setTimeout(typeWriter, 50);
        }
      };
      
      setTimeout(typeWriter, 1000);
    }
  }, []);

  return (
    <section className="relative py-20 sm:py-32 md:py-40">
      <div className="absolute inset-0 bg-background-light dark:bg-background-dark">
        <div 
          className="absolute inset-0 bg-cover bg-center" 
          style={{
            backgroundImage: 'url("https://lh3.googleusercontent.com/aida-public/AB6AXuCIhfPpVvBr5Oni0xvydw25VymcFvHiSNH3gT81Tx5M5e7pJLN7QAzcWjDB33qf1vvJI8j8GZpbUJ5qMsAFy_AyQvWJcJLrRyWB3S_YxGMr63sA3wlFNTnIbfMdekMrpGMZnD9viGZYAKyurtJOMwNTRzJ1r3vqGkYCGcWz_Sc0dQJcgEt8YPkCulTtJOAuzeAohde5dx-jVw4_xKB2m5AsjZoKR-mzhZ0g7QDxpRFTX_S_H61hDsHY4x9ZfyYalxNrPXkX6EEk22yU")'
          }}
        ></div>
        <div className="absolute inset-0 bg-gradient-to-t from-background-dark via-background-dark/80 to-transparent"></div>
      </div>
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 relative">
        <div className="max-w-3xl mx-auto text-center">
          <h1 
            ref={headlineRef}
            className="text-4xl sm:text-5xl md:text-7xl font-extrabold tracking-tighter text-white"
          >
            Stop Phishing Before it Lands.
          </h1>
          <p className="mt-6 text-lg md:text-xl text-gray-300 max-w-2xl mx-auto">
            Restus is the only solution that stops phishing attacks before they reach your inbox. Our AI-powered technology analyzes emails in real-time, identifying and blocking malicious content before it can cause harm.
          </p>
        </div>
      </div>
    </section>
  );
};

export default Hero;

