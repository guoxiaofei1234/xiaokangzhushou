import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    uid:   localStorage.getItem('uid')   || '',
    spt:   localStorage.getItem('spt')   || '',
    phone: localStorage.getItem('phone') || ''
  }),
  actions: {
    setUser({ uid, spt, phone, token }) {
      this.uid = uid; this.spt = spt; this.phone = phone
      localStorage.setItem('uid', uid)
      localStorage.setItem('spt', spt)
      localStorage.setItem('phone', phone)
      localStorage.setItem('token', token)
    },
    logout() {
      this.uid = this.spt = this.phone = ''
      localStorage.clear()
    }
  }
})