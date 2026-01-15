import '@testing-library/jest-dom'
import { render, screen } from '@testing-library/react'
import Page from '../app/page'

describe('Home Page', () => {
    it('renders without crashing', () => {
        render(<Page />)

        // Example: Check if a specific text or heading exists
        // const heading = screen.getByRole('heading', { level: 1 })
        // expect(heading).toBeInTheDocument()

        // For now, just ensure render didn't throw
    })
})