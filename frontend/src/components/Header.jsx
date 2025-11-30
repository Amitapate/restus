import { Link } from 'react-router-dom';

const Header = () => {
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
    <header className="sticky top-0 z-50 w-full border-b border-gray-200/50 dark:border-gray-800/50 bg-background-light/80 dark:bg-background-dark/80 backdrop-blur-sm">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          <Link to="/" className="flex items-center gap-4">
            <svg className="h-8 w-8 text-primary" fill="none" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
              <path clipRule="evenodd" d="M24 4H42V17.3333V30.6667H24V44H6V30.6667V17.3333H24V4Z" fill="currentColor" fillRule="evenodd"></path>
            </svg>
            <h2 className="text-xl font-bold text-gray-900 dark:text-white">Restus</h2>
          </Link>
          <nav className="hidden md:flex items-center gap-6">
            <a 
              className="text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary dark:hover:text-primary transition-colors" 
              href="#product"
              onClick={(e) => handleScrollToSection(e, '#product')}
            >
              Product
            </a>
            <a 
              className="text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary dark:hover:text-primary transition-colors" 
              href="#security"
              onClick={(e) => handleScrollToSection(e, '#security')}
            >
              Security
            </a>
            <a 
              className="text-sm font-medium text-gray-600 dark:text-gray-300 hover:text-primary dark:hover:text-primary transition-colors" 
              href="#resources"
              onClick={(e) => handleScrollToSection(e, '#resources')}
            >
              Resources
            </a>
          </nav>
          <div className="flex items-center gap-2">
            <Link className="hidden sm:inline-flex items-center justify-center rounded-lg h-10 px-4 text-sm font-semibold text-gray-700 dark:text-gray-200 bg-gray-200/50 dark:bg-gray-800/50 hover:bg-gray-200 dark:hover:bg-gray-800 transition-colors" to="/login">Login</Link>
            <Link className="inline-flex items-center justify-center rounded-lg h-10 px-4 bg-primary text-sm font-semibold text-white hover:bg-primary/90 transition-colors shadow-sm" to="/register">Get Started</Link>
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;

