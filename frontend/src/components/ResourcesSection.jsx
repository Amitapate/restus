const ResourcesSection = () => {
  const blogPosts = [
    {
      date: "July 15, 2024",
      category: "Blog",
      title: "The Evolution of Phishing: Trends and Tactics in 2024",
      description: "Explore the latest phishing trends and tactics, including AI-driven attacks and social engineering techniques. Learn how to protect your organization from these evolving threats.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCyPnmbfMx2LBUeBiH6wlrWvlHUxQp5j-kUaw5UFl8OaPC_nALw9657Fv52we3PZ1OSFMmNrHBnIq88F65NB5kPgi7oUf-uaOI4EqHft-4i8XWJE2jQLVUFGiojQAAJX3YXt6p7mc2HOrbg96-bm8qj0NnTHKM_5Y6IAMl0Sx3QXjEGrnmndgW3YTdJ6FmUKyCbNgDa7tVvHlFEgbfderbX1jSJXn9Fgq7vpOa2eWcbD5q8dPIX6B9ohTssUIiJk_L6He83NnA8eerQ"
    },
    {
      date: "June 28, 2024",
      category: "Case Study: >95% Accuracy",
      isHighlight: true,
      title: "How a Mid-Sized Company Achieved >95% Phishing Detection Accuracy",
      description: "Discover how a mid-sized company improved its phishing detection accuracy to over 95% using Restus's advanced security solutions. This case study highlights the effectiveness of our technology in real-world scenarios.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuAOFcnmBfedAuODBFBxH3ZocsDcDU4CbmlGsQDRChsgHFKezj5Xwmcah_Hd47vyxg2PPmBeZF9MUOnkRGXjbenRfQDY7hokEwhh-RslIeri2DEG5gBuwChN8EDvIUV9c6yy5JAvICriuhs38lkL4aY-pH9sxKO_55E5lFtTBeXljZ8hEGkvsQs_hlja4fFDCIfK8aLjMwD2cg24l8pVhmVyjgyM0OEqntRYt_2XrDoZGt0QQ6Uzjo8u3l24pEzdofKYo1ASDWEDBew1"
    },
    {
      date: "June 10, 2024",
      category: "Threat Intelligence",
      title: "Threat Intelligence Report: Q2 2024",
      description: "Get the latest insights into the threat landscape with our Q2 2024 Threat Intelligence Report. This report provides detailed analysis of emerging threats, attack vectors, and recommended security measures.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuCOHJwNPYW_7DlqNxWA1D6Kb5E1L5aySjbJ8vsFulymT83nIQoH2-_bFQWqvCMpn7FN02o6Ipb21hCyll6uli6R0Ut-m89TJvxtuBFS3_2cTsEgrtWKMvJKbJtouE1nOPsQpmGFN2ureiIGpoYnbWEFJ6nduLU6YP7LjhD3-1sNYk599lCI9D6Zk7ZFt74hNI2dZCSrE_5EQZzlh05VKJ_OSWqGqSjPgzN5iI7FKkIY9YOb4D7EWEiBM3f42tn4h82w-tLdU3bkhry7"
    },
    {
      date: "July 1, 2024",
      category: "Security News",
      title: "Security News Roundup: July 2024",
      description: "Stay up-to-date with the latest security news and developments. This roundup covers recent breaches, vulnerabilities, and industry trends to keep you informed.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuDSahje06wAmUtC9m6O5brKVKNk1o26VM1CnIKApSndHlMmCmb51HMIK9Rqib4J2wnIlNAhFpOD1mmWXiIHTqz7yFz5Vkjbjj9XfAN4jJ_DzV_vsqw0-AaudrzHfcYF5y-DhZa7j0zbJ7lMZxCRUGDBZoMdTznrdAIWBtTGv90287XM_fy28sdsHPCYAmZF_DnEmbk0boN4evz6n8LzZc7EZaJVp8o3OgGtkpoDO869ema6XwIBWOA4hsybjqH-4ofxpcdB1wVAxppm"
    }
  ];

  const whitePapers = [
    {
      title: "The Ultimate Guide to Phishing Prevention",
      description: "This comprehensive white paper provides an in-depth guide to phishing prevention, covering everything from employee training to advanced security technologies.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuA7XcKNfRohG0F7sAlElQ-xV946xfnCZRDYmTdyOHvlEVl4scBZ9Q1TBADQIdsaZ9gWPufaE45ljP8xgTJhlNCtcnj-RIwrUIBWtI-YrV5tEo9uiFX3Jxwklbau7Z_-4iJ96SH-F2SoMTR7weGFZnDZVtzOini-kUX6eYkZmaPB4QG57EPHB6A_SyRANny1uspuZ2xaNXqHcZi8RppIBUjHzMCm6XgzucgwliHPxWuhuPiDAYLN34Knn-WL_Z5ifxAlYzTcjrwmquBH"
    },
    {
      title: "Choosing the Right Security Solution for Your Business",
      description: "Learn how to select the best security solution for your business needs. This white paper offers a framework for evaluating different options and making informed decisions.",
      image: "https://lh3.googleusercontent.com/aida-public/AB6AXuA2tgG2f67tm_752SSnC4s-kYy8YSg2pQyZ6DdCo7ZIw1HWyPEYrvIsN-HAD1NoRa4OaVnDoFUiN0-6RVTFojG0WEwt_t-dEoXdlxCprLh7aJ8A4AEi1j3JhXcuRQ80APkdZOygxWuO-jd5BAfXGuOW1pF1aVD2xH_dbQaPEPsjfKzVz-QW0n3J_6x08y4SFgr6dI3ErlO-ZbeNaClmVzRNMZfJ0hRa2sAGeXBMzRXn8E5Rl0LUrifd3sQkzncSENIRSbL_ikJEkGsw"
    }
  ];

  return (
    <section id="resources" className="py-16 sm:py-24 bg-background-light dark:bg-background-dark border-t border-gray-200 dark:border-gray-800">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-4xl">
          <div className="mb-8 text-center">
            <h2 className="text-4xl font-extrabold tracking-tight text-gray-900 dark:text-white sm:text-5xl">Resources</h2>
            <p className="mt-4 text-lg text-gray-600 dark:text-gray-400">Thought leadership and helpful content to stay ahead of phishing threats.</p>
          </div>
          <div className="mb-12 border-b border-gray-200 dark:border-gray-700">
            <nav aria-label="Tabs" className="-mb-px flex justify-center space-x-8">
              <a className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 dark:text-gray-400 dark:hover:border-gray-500 dark:hover:text-gray-300 whitespace-nowrap border-b-2 px-1 py-4 text-sm font-medium" href="#"> All </a>
              <a aria-current="page" className="border-primary text-primary whitespace-nowrap border-b-2 px-1 py-4 text-sm font-medium" href="#"> Blog </a>
              <a className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 dark:text-gray-400 dark:hover:border-gray-500 dark:hover:text-gray-300 whitespace-nowrap border-b-2 px-1 py-4 text-sm font-medium" href="#"> Case Studies </a>
              <a className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 dark:text-gray-400 dark:hover:border-gray-500 dark:hover:text-gray-300 whitespace-nowrap border-b-2 px-1 py-4 text-sm font-medium" href="#"> White Papers </a>
            </nav>
          </div>
          <div className="space-y-16">
            <section>
              <h3 className="mb-8 text-2xl font-bold text-gray-900 dark:text-white">Latest Blog Posts</h3>
              <div className="space-y-12">
                {blogPosts.map((post, index) => (
                  <article key={index} className="flex flex-col items-start gap-6 sm:flex-row">
                    <div className="flex-1">
                      <div className="mb-2 text-sm text-gray-500 dark:text-gray-400">
                        <span>{post.date}</span>
                        <span className="mx-1">·</span>
                        <span className={post.isHighlight ? "font-bold text-green-600 dark:text-green-400" : ""}>{post.category}</span>
                      </div>
                      <h4 className="mb-2 text-xl font-bold leading-tight text-gray-900 dark:text-white">
                        <a className="hover:text-primary dark:hover:text-primary" href="#">{post.title}</a>
                      </h4>
                      <p className="mb-4 text-gray-600 dark:text-gray-400">{post.description}</p>
                      <a className="font-bold text-primary hover:underline" href="#">Read More →</a>
                    </div>
                    <a className="block w-full sm:w-1/3" href="#">
                      <div 
                        className="aspect-video w-full rounded-lg bg-cover bg-center" 
                        style={{ backgroundImage: `url("${post.image}")` }}
                      ></div>
                    </a>
                  </article>
                ))}
              </div>
            </section>
            <section>
              <h3 className="mb-8 text-2xl font-bold text-gray-900 dark:text-white">White Papers</h3>
              <div className="grid grid-cols-1 gap-8 md:grid-cols-2">
                {whitePapers.map((paper, index) => (
                  <article key={index} className="flex flex-col items-start">
                    <a className="block w-full mb-4" href="#">
                      <div 
                        className="aspect-video w-full rounded-lg bg-cover bg-center" 
                        style={{ backgroundImage: `url("${paper.image}")` }}
                      ></div>
                    </a>
                    <div className="mb-2 text-sm text-gray-500 dark:text-gray-400">
                      <span>White Paper</span>
                    </div>
                    <h4 className="mb-2 text-lg font-bold leading-tight text-gray-900 dark:text-white">
                      <a className="hover:text-primary dark:hover:text-primary" href="#">{paper.title}</a>
                    </h4>
                    <p className="mb-4 flex-grow text-gray-600 dark:text-gray-400">{paper.description}</p>
                    <a className="inline-block rounded-lg bg-primary/10 px-4 py-2 text-sm font-bold text-primary hover:bg-primary/20 dark:bg-primary/20 dark:hover:bg-primary/30" href="#">Download PDF</a>
                  </article>
                ))}
              </div>
            </section>
          </div>
        </div>
      </div>
    </section>
  );
};

export default ResourcesSection;

