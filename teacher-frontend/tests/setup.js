import { vi } from 'vitest'

global.localStorage = {
  _data: {},
  getItem(key) {
    return this._data[key] || null
  },
  setItem(key, value) {
    this._data[key] = String(value)
  },
  removeItem(key) {
    delete this._data[key]
  },
  clear() {
    this._data = {}
  }
}

class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}
global.ResizeObserver = ResizeObserverMock

Element.prototype.scrollTo = vi.fn()

class IntersectionObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}
global.IntersectionObserver = IntersectionObserverMock

Object.defineProperty(window, 'getComputedStyle', {
  value: () => ({
    getPropertyValue: () => ''
  })
})
