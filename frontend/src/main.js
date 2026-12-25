import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import './style.css'
import App from './App.vue'
import PlannerPage from './PlannerPage.vue'

const router = createRouter({
  history: createWebHistory('/holidays'),
  routes: [{ path: '/', name: 'Planner', component: PlannerPage }],
})

createApp(App).use(router).mount('#app')
