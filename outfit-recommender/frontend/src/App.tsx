import { useState, useCallback } from 'react';
import { Recommend } from './pages/Recommend';
import { ProductDetail } from './pages/ProductDetail';
import type { Product } from './types';
import './index.css';

type Page = 'recommend' | 'product-detail';

function App() {
  const [currentPage, setCurrentPage] = useState<Page>('recommend');
  const [selectedProductId, setSelectedProductId] = useState<string | null>(null);

  const handleNavigateToProduct = useCallback((product: Product) => {
    setSelectedProductId(product.id);
    setCurrentPage('product-detail');
    // Update URL without full reload
    window.history.pushState({}, '', `?sku=${product.id}`);
  }, []);

  const handleBack = useCallback(() => {
    setCurrentPage('recommend');
    setSelectedProductId(null);
    window.history.pushState({}, '', '/');
  }, []);

  // Handle browser back/forward
  if (typeof window !== 'undefined') {
    window.onpopstate = () => {
      const params = new URLSearchParams(window.location.search);
      const sku = params.get('sku');
      if (sku) {
        setSelectedProductId(sku);
        setCurrentPage('product-detail');
      } else {
        setCurrentPage('recommend');
        setSelectedProductId(null);
      }
    };
  }

  switch (currentPage) {
    case 'product-detail':
      return (
        <ProductDetail
          productId={selectedProductId ?? undefined}
          onBack={handleBack}
          onNavigateToProduct={handleNavigateToProduct}
        />
      );
    case 'recommend':
    default:
      return <Recommend />;
  }
}

export default App;
