// Optional: configure or set up a testing framework before each test.
import '@testing-library/jest-dom'

// Mock global fetch karena tidak tersedia di environment Jest (JSDOM)
if (typeof global.fetch === 'undefined') {
    global.fetch = jest.fn(() =>
        Promise.resolve({
            json: () => Promise.resolve({}),
            ok: true,
            status: 200,
        })
    )
}