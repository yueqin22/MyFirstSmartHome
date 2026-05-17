<!-- components/Header.vue -->
<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-light fixed-top">
    <div class="container-fluid">
      <a class="navbar-brand" href="/">
        <img src="/public/Image_1701862514452.png" alt="Home" class="me-2" width="24" height="24">
        Smart Home
      </a>
      <button class="navbar-toggler" type="button" data-toggle="collapse" data-target="#navbarNav" aria-controls="navbarNav" aria-expanded="false" aria-label="Toggle navigation">
        <span class="navbar-toggler-icon"></span>
      </button>
      <div class="collapse navbar-collapse" id="navbarNav">
        <ul class="navbar-nav">
          <li class="nav-item">
            <router-link to="/aircon" class="nav-link">❄️ Air Conditioner</router-link>
          </li>
          <li class="nav-item">
            <router-link to="/light" class="nav-link">💡 Light</router-link>
          </li>
          <li class="nav-item">
            <router-link to="/door" class="nav-link">🔒 Door Lock</router-link>
          </li>
          <li class="nav-item">
            <router-link to="/curtain" class="nav-link">🚪 Curtain</router-link>
          </li>
          <li class="nav-item">
            <!-- 修改为 router-link -->
            <router-link to="/settings" class="nav-link">⚙️ Settings</router-link> 
          </li>
          <li class="nav-item">
            <!-- 修改为 router-link -->
            <router-link to="/help" class="nav-link">❓ Help</router-link>
          </li>
        </ul>
        <ul class="navbar-nav ml-auto"> 
          <li class="nav-item dropdown">
            <a 
              class="nav-link dropdown-toggle" 
              href="#" 
              id="userDropdown" 
              role="button" 
              data-toggle="dropdown" 
              aria-haspopup="true" 
              aria-expanded="false"
            >
              <img src="/public/David.png" alt="Avatar" class="rounded-circle me-2" width="37" height="37">
              {{ currentUser }}
            </a>
            <div class="dropdown-menu dropdown-menu-right" aria-labelledby="userDropdown"> 
              <router-link class="dropdown-item" to="/register">Logout</router-link>
              <div class="dropdown-divider"></div>
              <h6 class="dropdown-header">Historical login record</h6>
              <template v-for="user in users" :key="user.username">
                <a class="dropdown-item" @click="switchUser(user.username)">{{ user.username }}</a>
              </template>
            </div>
          </li>
        </ul>
      </div>
    </div>
  </nav>
</template>

<script>
export default {
  name: 'Header',
  data() {
    return {
      users: [],
      currentUser: 'David'
    };
  },
  mounted() {
    this.loadUsers();
    const currentUser = localStorage.getItem('currentUser');
    if (currentUser) {
      this.currentUser = currentUser;
    }
  },
  methods: {
    loadUsers() {
      this.users = JSON.parse(localStorage.getItem('users')) || [];
    },
    switchUser(username) {
      this.currentUser = username;
      localStorage.setItem('currentUser', username);
    }
  }
};
</script>

<style scoped>
.navbar {
  height: 50px;
}

.navbar-brand {
  display: flex;
  align-items: center;
}

.nav-link {
  color: #007bff;
}

.nav-link:hover {
  color: #0056b3;
}

.navbar-nav .nav-link {
  padding: 0.5rem 1rem;
}

.dropdown-menu {
  margin-top: 8px; 
}
</style>