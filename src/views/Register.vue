<!-- views/Register.vue -->
<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header bg-primary text-white text-center">
            <h2>user register</h2>
          </div>
          <div class="card-body">
            <form @submit.prevent="register">
              <div class="form-group">
                <label for="username">username</label>
                <input 
                  type="text" 
                  class="form-control" 
                  id="username" 
                  v-model="username"
                  placeholder="Please enter the username"
                  required
                >
              </div>
              <div class="form-group">
                <label for="password">password</label>
                <input 
                  type="password" 
                  class="form-control" 
                  id="password" 
                  v-model="password"
                  placeholder="Please enter your password"
                  required
                >
              </div>
              <button type="submit" class="btn btn-primary btn-block mt-3">Login</button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'Register',
  data() {
    return {
      username: '',
      password: ''
    };
  },
  methods: {
    register() {
      const users = JSON.parse(localStorage.getItem('users')) || [];
      users.push({ username: this.username, password: this.password });
      localStorage.setItem('users', JSON.stringify(users));
      localStorage.setItem('currentUser', this.username);
      this.$router.push('/');
    }
  }
};
</script>

<style scoped>
.card {
  max-width: 400px;
}
</style>