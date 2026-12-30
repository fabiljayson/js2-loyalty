import { render, screen } from '@testing-library/react';

import App from './App';

describe('App', () => {
  it('renders the landing page heading', () => {
    render(<App />);
    expect(screen.getByRole('heading', { name: 'JS2 Loyalty' })).toBeInTheDocument();
  });
});
