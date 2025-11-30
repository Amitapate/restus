import { useEffect } from 'react';
import Header from '../components/Header';
import Hero from '../components/Hero';
import ProductSection from '../components/ProductSection';
import SecuritySection from '../components/SecuritySection';
import ResourcesSection from '../components/ResourcesSection';
import ContactSection from '../components/ContactSection';
import { useSmoothScroll, useScrollAnimation } from '../hooks/useSmoothScroll';

const Home = () => {
  useSmoothScroll();
  useScrollAnimation();

  useEffect(() => {
    // Keyboard navigation
    const handleKeyDown = (e) => {
      if (e.key === 'Tab') {
        document.body.classList.add('keyboard-navigation');
      }
    };

    const handleMouseDown = () => {
      document.body.classList.remove('keyboard-navigation');
    };

    document.addEventListener('keydown', handleKeyDown);
    document.addEventListener('mousedown', handleMouseDown);

    return () => {
      document.removeEventListener('keydown', handleKeyDown);
      document.removeEventListener('mousedown', handleMouseDown);
    };
  }, []);

  return (
    <div className="relative flex min-h-screen w-full flex-col bg-background-light dark:bg-background-dark font-display text-gray-800 dark:text-gray-200">
      <Header />
      <main className="flex-grow">
        <Hero />
        <ProductSection />
        <SecuritySection />
        <ResourcesSection />
        <ContactSection />
      </main>
    </div>
  );
};

export default Home;

