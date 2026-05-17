// router.js
import { createRouter, createWebHistory } from 'vue-router'
import Home from './views/home.vue'
import Aircon from './views/aircon.vue'
import Light from './views/light.vue'
import Door from './views/door.vue'
import Curtain from './views/curtain.vue'
import Register from './views/Register.vue' 
import ChangePassword from './views/ChangePassword.vue' // 新增更改密码组件
import Help from './views/Help.vue' // 导入帮助信息组件

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/aircon',
    name: 'Aircon',
    component: Aircon
  },
  {
    path: '/light',
    name: 'Light',
    component: Light
  },
  {
    path: '/door',
    name: 'Door',
    component: Door
  },
  {
    path: '/curtain',
    name: 'Curtain',
    component: Curtain
  },
  {
    path: '/register', 
    name: 'Register',
    component: Register
  },
  {
    path: '/settings', 
    name: 'Settings',
    component: ChangePassword
  },
  {
    path: '/help',
    name: 'Help',
    component: Help
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

export default router