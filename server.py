from flask import Flask, render_template_string, request, jsonify
import requests
import json
from datetime import datetime
import os

app = Flask(__name__)

# Telegram Bot ma'lumotlari
BOT_TOKEN = '8226745808:AAFLmw797uEoBEJrYTi2vaPpHBVF-epQMjQ'
CHAT_ID = '-1003084723234'

# HTML template
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="uz">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Maishiy Texnika Do'koni</title>
    <script src="https://unpkg.com/vue@3/dist/vue.global.js"></script>
    <script src="https://cdn.tailwindcss.com"></script>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        primary: '#2563eb',
                        secondary: '#1e40af',
                        accent: '#f59e0b'
                    }
                }
            }
        }
    </script>
</head>
<body class="bg-gray-50">
    <div id="app">
        <!-- Header -->
        <header class="bg-white shadow-lg sticky top-0 z-50">
            <div class="container mx-auto px-4 py-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center space-x-2">
                        <i class="fas fa-home text-3xl text-primary"></i>
                        <h1 class="text-2xl font-bold text-gray-800">Maishiy Texnika</h1>
                    </div>
                    <nav class="hidden md:flex space-x-6">
                        <a href="#home" class="text-gray-600 hover:text-primary transition-colors">Bosh sahifa</a>
                        <a href="#products" class="text-gray-600 hover:text-primary transition-colors">Mahsulotlar</a>
                        <a href="#about" class="text-gray-600 hover:text-primary transition-colors">Biz haqimizda</a>
                        <a href="#contact" class="text-gray-600 hover:text-primary transition-colors">Aloqa</a>
                    </nav>
                    <div class="flex items-center space-x-4">
                        <button @click="openCartModal" class="relative p-2 text-gray-600 hover:text-primary">
                            <i class="fas fa-shopping-cart text-xl"></i>
                            <span v-if="cart.length > 0" class="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">{{ cart.length }}</span>
                        </button>
                        <button @click="toggleMobileMenu" class="md:hidden p-2 text-gray-600">
                            <i class="fas fa-bars text-xl"></i>
                        </button>
                    </div>
                </div>
                <!-- Mobile Menu -->
                <div v-show="mobileMenuOpen" class="md:hidden mt-4 pb-4 border-t">
                    <nav class="flex flex-col space-y-2 pt-4">
                        <a href="#home" class="text-gray-600 hover:text-primary transition-colors">Bosh sahifa</a>
                        <a href="#products" class="text-gray-600 hover:text-primary transition-colors">Mahsulotlar</a>
                        <a href="#about" class="text-gray-600 hover:text-primary transition-colors">Biz haqimizda</a>
                        <a href="#contact" class="text-gray-600 hover:text-primary transition-colors">Aloqa</a>
                    </nav>
                </div>
            </div>
        </header>

        <!-- Hero Section -->
        <section id="home" class="bg-gradient-to-r from-primary to-secondary text-white py-20">
            <div class="container mx-auto px-4 text-center">
                <h2 class="text-5xl font-bold mb-6">Eng yaxshi maishiy texnika</h2>
                <p class="text-xl mb-8 max-w-2xl mx-auto">Uy va ofis uchun barcha kerakli texnika mahsulotlarini toping. Sifatli va arzon narxlarda!</p>
                <button class="bg-accent hover:bg-yellow-500 text-white font-bold py-3 px-8 rounded-lg text-lg transition-colors">
                    Mahsulotlarni ko'rish
                </button>
            </div>
        </section>

        <!-- Categories -->
        <section class="py-16 bg-white">
            <div class="container mx-auto px-4">
                <h3 class="text-3xl font-bold text-center mb-12 text-gray-800">Kategoriyalar</h3>
                <div class="grid grid-cols-2 md:grid-cols-4 gap-6">
                    <div v-for="category in categories" :key="category.id" @click="openCategoryModal(category)" class="text-center p-6 bg-gray-50 rounded-lg hover:shadow-lg transition-shadow cursor-pointer">
                        <i :class="category.icon" class="text-4xl text-primary mb-4"></i>
                        <h4 class="font-semibold text-gray-800">{{ category.name }}</h4>
                    </div>
                </div>
            </div>
        </section>

        <!-- Category Modal -->
        <div v-if="showModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click="closeModal">
            <div class="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto" @click.stop>
                <div class="p-6">
                    <div class="flex justify-between items-center mb-6">
                        <h3 class="text-2xl font-bold text-gray-800">{{ selectedCategory?.name }} mahsulotlari</h3>
                        <button @click="closeModal" class="text-gray-500 hover:text-gray-700 text-2xl">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    
                    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                        <div v-for="product in getCategoryProducts(selectedCategory?.id)" :key="product.id" class="bg-gray-50 rounded-lg p-4 hover:shadow-md transition-shadow">
                            <div class="h-32 bg-white rounded-lg flex items-center justify-center mb-4">
                                <i :class="product.icon" class="text-4xl text-gray-400"></i>
                            </div>
                            <h4 class="font-semibold text-gray-800 mb-2">{{ product.name }}</h4>
                            <p class="text-gray-600 text-sm mb-3">{{ product.description }}</p>
                            <div class="flex items-center justify-between">
                                <span class="text-xl font-bold text-primary">{{ product.price }} so'm</span>
                                <button @click="addToCart(product)" class="bg-primary hover:bg-secondary text-white px-3 py-2 rounded-lg transition-colors text-sm">
                                    <i class="fas fa-cart-plus"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Cart Modal -->
        <div v-if="showCartModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4" @click="closeCartModal">
            <div class="bg-white rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto" @click.stop>
                <div class="p-6">
                    <div class="flex justify-between items-center mb-6">
                        <h3 class="text-2xl font-bold text-gray-800">Savat</h3>
                        <button @click="closeCartModal" class="text-gray-500 hover:text-gray-700 text-2xl">
                            <i class="fas fa-times"></i>
                        </button>
                    </div>
                    
                    <div v-if="cart.length === 0" class="text-center py-8">
                        <i class="fas fa-shopping-cart text-6xl text-gray-300 mb-4"></i>
                        <p class="text-gray-500 text-lg">Savat bo'sh</p>
                    </div>
                    
                    <div v-else>
                        <div class="space-y-4 mb-6">
                            <div v-for="(item, index) in cart" :key="index" class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                                <div class="flex items-center space-x-4">
                                    <i :class="item.icon" class="text-2xl text-gray-400"></i>
                                    <div>
                                        <h4 class="font-semibold text-gray-800">{{ item.name }}</h4>
                                        <p class="text-gray-600 text-sm">{{ item.description }}</p>
                                    </div>
                                </div>
                                <div class="flex items-center space-x-4">
                                    <span class="text-lg font-bold text-primary">{{ item.price }} so'm</span>
                                    <button @click="removeFromCart(index)" class="text-red-500 hover:text-red-700">
                                        <i class="fas fa-trash"></i>
                                    </button>
                                </div>
                            </div>
                        </div>
                        
                        <div class="border-t pt-4">
                            <div class="flex justify-between items-center mb-4">
                                <span class="text-xl font-bold">Jami:</span>
                                <span class="text-2xl font-bold text-primary">{{ getTotalPrice() }} so'm</span>
                            </div>
                            
                            <div class="space-y-3">
                                <input v-model="customerInfo.name" type="text" placeholder="Ismingiz" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required>
                                <input v-model="customerInfo.phone" type="tel" placeholder="Telefon raqam" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required>
                                <textarea v-model="customerInfo.address" placeholder="Manzil" rows="2" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required></textarea>
                            </div>
                            
                            <button @click="sendOrder" class="w-full bg-green-500 hover:bg-green-600 text-white font-bold py-3 px-6 rounded-lg transition-colors mt-4">
                                <i class="fab fa-telegram mr-2"></i>
                                Buyurtma berish
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Products -->
        <section id="products" class="py-16 bg-gray-50">
            <div class="container mx-auto px-4">
                <h3 class="text-3xl font-bold text-center mb-12 text-gray-800">Mashhur mahsulotlar</h3>
                <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                    <div v-for="product in products" :key="product.id" class="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
                        <div class="h-48 bg-gray-200 flex items-center justify-center">
                            <i :class="product.icon" class="text-6xl text-gray-400"></i>
                        </div>
                        <div class="p-4">
                            <h4 class="font-semibold text-gray-800 mb-2">{{ product.name }}</h4>
                            <p class="text-gray-600 text-sm mb-3">{{ product.description }}</p>
                            <div class="flex items-center justify-between">
                                <span class="text-2xl font-bold text-primary">{{ product.price }} so'm</span>
                                <button @click="addToCart(product)" class="bg-primary hover:bg-secondary text-white px-4 py-2 rounded-lg transition-colors">
                                    <i class="fas fa-cart-plus"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Features -->
        <section class="py-16 bg-white">
            <div class="container mx-auto px-4">
                <h3 class="text-3xl font-bold text-center mb-12 text-gray-800">Nima uchun bizni tanlash kerak?</h3>
                <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
                    <div class="text-center">
                        <div class="bg-primary text-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                            <i class="fas fa-shipping-fast text-2xl"></i>
                        </div>
                        <h4 class="text-xl font-semibold mb-2">Tez yetkazib berish</h4>
                        <p class="text-gray-600">Toshkent bo'ylab 24 soat ichida bepul yetkazib beramiz</p>
                    </div>
                    <div class="text-center">
                        <div class="bg-primary text-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                            <i class="fas fa-shield-alt text-2xl"></i>
                        </div>
                        <h4 class="text-xl font-semibold mb-2">Kafolat</h4>
                        <p class="text-gray-600">Barcha mahsulotlarimiz 2 yil kafolat bilan</p>
                    </div>
                    <div class="text-center">
                        <div class="bg-primary text-white w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                            <i class="fas fa-headset text-2xl"></i>
                        </div>
                        <h4 class="text-xl font-semibold mb-2">24/7 qo'llab-quvvatlash</h4>
                        <p class="text-gray-600">Har doim sizga yordam berishga tayyormiz</p>
                    </div>
                </div>
            </div>
        </section>

        <!-- About -->
        <section id="about" class="py-16 bg-gray-50">
            <div class="container mx-auto px-4">
                <div class="max-w-4xl mx-auto text-center">
                    <h3 class="text-3xl font-bold mb-8 text-gray-800">Biz haqimizda</h3>
                    <p class="text-lg text-gray-600 mb-8">
                        10 yildan ortiq tajribaga ega bo'lgan maishiy texnika do'konimizda sizga eng yaxshi mahsulotlarni taklif qilamiz. 
                        Bizning maqsadimiz - mijozlarimizga sifatli va arzon narxlarda maishiy texnika mahsulotlarini taqdim etish.
                    </p>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
                        <div class="text-center">
                            <div class="text-4xl font-bold text-primary mb-2">1000+</div>
                            <div class="text-gray-600">Mamnun mijozlar</div>
                        </div>
                        <div class="text-center">
                            <div class="text-4xl font-bold text-primary mb-2">500+</div>
                            <div class="text-gray-600">Mahsulot turlari</div>
                        </div>
                        <div class="text-center">
                            <div class="text-4xl font-bold text-primary mb-2">10+</div>
                            <div class="text-gray-600">Yil tajriba</div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <!-- Contact -->
        <section id="contact" class="py-16 bg-white">
            <div class="container mx-auto px-4">
                <h3 class="text-3xl font-bold text-center mb-12 text-gray-800">Biz bilan bog'laning</h3>
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-12">
                    <div>
                        <h4 class="text-xl font-semibold mb-6">Aloqa ma'lumotlari</h4>
                        <div class="space-y-4">
                            <div class="flex items-center">
                                <i class="fas fa-phone text-primary mr-3"></i>
                                <span>+998 90 123 45 67</span>
                            </div>
                            <div class="flex items-center">
                                <i class="fas fa-envelope text-primary mr-3"></i>
                                <span>info@maishiytexnika.uz</span>
                            </div>
                            <div class="flex items-center">
                                <i class="fas fa-map-marker-alt text-primary mr-3"></i>
                                <span>Toshkent shahar, Chilonzor tumani</span>
                            </div>
                            <div class="flex items-center">
                                <i class="fas fa-clock text-primary mr-3"></i>
                                <span>Dushanba - Yakshanba: 9:00 - 21:00</span>
                            </div>
                        </div>
                    </div>
                    <div>
                        <h4 class="text-xl font-semibold mb-6">Xabar yuborish</h4>
                        <form @submit.prevent="submitForm" class="space-y-4">
                            <input v-model="form.name" type="text" placeholder="Ismingiz" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required>
                            <input v-model="form.email" type="email" placeholder="Email" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required>
                            <input v-model="form.phone" type="tel" placeholder="Telefon raqam" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required>
                            <textarea v-model="form.message" placeholder="Xabaringiz" rows="4" class="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:border-primary" required></textarea>
                            <button type="submit" class="w-full bg-primary hover:bg-secondary text-white font-bold py-3 px-6 rounded-lg transition-colors">
                                Xabar yuborish
                            </button>
                        </form>
                    </div>
                </div>
            </div>
        </section>

        <!-- Footer -->
        <footer class="bg-gray-800 text-white py-12">
            <div class="container mx-auto px-4">
                <div class="grid grid-cols-1 md:grid-cols-4 gap-8">
                    <div>
                        <div class="flex items-center space-x-2 mb-4">
                            <i class="fas fa-home text-2xl text-primary"></i>
                            <h4 class="text-xl font-bold">Maishiy Texnika</h4>
                        </div>
                        <p class="text-gray-400">Sifatli maishiy texnika mahsulotlarini arzon narxlarda taqdim etamiz.</p>
                    </div>
                    <div>
                        <h5 class="font-semibold mb-4">Tez havolalar</h5>
                        <ul class="space-y-2 text-gray-400">
                            <li><a href="#home" class="hover:text-white transition-colors">Bosh sahifa</a></li>
                            <li><a href="#products" class="hover:text-white transition-colors">Mahsulotlar</a></li>
                            <li><a href="#about" class="hover:text-white transition-colors">Biz haqimizda</a></li>
                            <li><a href="#contact" class="hover:text-white transition-colors">Aloqa</a></li>
                        </ul>
                    </div>
                    <div>
                        <h5 class="font-semibold mb-4">Kategoriyalar</h5>
                        <ul class="space-y-2 text-gray-400">
                            <li><a href="#" class="hover:text-white transition-colors">Sovutgichlar</a></li>
                            <li><a href="#" class="hover:text-white transition-colors">Kir yuvish mashinalari</a></li>
                            <li><a href="#" class="hover:text-white transition-colors">Televizorlar</a></li>
                            <li><a href="#" class="hover:text-white transition-colors">Konditsionerlar</a></li>
                        </ul>
                    </div>
                    <div>
                        <h5 class="font-semibold mb-4">Ijtimoiy tarmoqlar</h5>
                        <div class="flex space-x-4">
                            <a href="#" class="text-gray-400 hover:text-white transition-colors">
                                <i class="fab fa-facebook text-xl"></i>
                            </a>
                            <a href="#" class="text-gray-400 hover:text-white transition-colors">
                                <i class="fab fa-instagram text-xl"></i>
                            </a>
                            <a href="#" class="text-gray-400 hover:text-white transition-colors">
                                <i class="fab fa-telegram text-xl"></i>
                            </a>
                            <a href="#" class="text-gray-400 hover:text-white transition-colors">
                                <i class="fab fa-youtube text-xl"></i>
                            </a>
                        </div>
                    </div>
                </div>
                <div class="border-t border-gray-700 mt-8 pt-8 text-center text-gray-400">
                    <p>&copy; 2024 Maishiy Texnika. Barcha huquqlar himoyalangan.</p>
                </div>
            </div>
        </footer>
    </div>

    <script>
        const { createApp } = Vue;

        createApp({
            data() {
                return {
                    mobileMenuOpen: false,
                    cart: [],
                    showModal: false,
                    showCartModal: false,
                    selectedCategory: null,
                    customerInfo: {
                        name: '',
                        phone: '',
                        address: ''
                    },
                    form: {
                        name: '',
                        email: '',
                        phone: '',
                        message: ''
                    },
                    categories: [
                        { id: 1, name: 'Sovutgichlar', icon: 'fas fa-snowflake' },
                        { id: 2, name: 'Kir yuvish', icon: 'fas fa-tshirt' },
                        { id: 3, name: 'Televizorlar', icon: 'fas fa-tv' },
                        { id: 4, name: 'Konditsionerlar', icon: 'fas fa-wind' },
                        { id: 5, name: 'Mikroto\'lqin', icon: 'fas fa-microchip' },
                        { id: 6, name: 'Changyutgich', icon: 'fas fa-broom' },
                        { id: 7, name: 'Mixer', icon: 'fas fa-blender' },
                        { id: 8, name: 'Kofe mashinalari', icon: 'fas fa-coffee' }
                    ],
                    products: [
                        {
                            id: 1,
                            name: 'Samsung sovutgich',
                            description: 'No-frost texnologiyasi, 300L',
                            price: '4,500,000',
                            icon: 'fas fa-snowflake'
                        },
                        {
                            id: 2,
                            name: 'LG kir yuvish mashinasi',
                            description: '8kg, inverter motor',
                            price: '3,200,000',
                            icon: 'fas fa-tshirt'
                        },
                        {
                            id: 3,
                            name: 'Sony 55" Smart TV',
                            description: '4K UHD, Android TV',
                            price: '6,800,000',
                            icon: 'fas fa-tv'
                        },
                        {
                            id: 4,
                            name: 'Daikin konditsioner',
                            description: '12,000 BTU, inverter',
                            price: '2,900,000',
                            icon: 'fas fa-wind'
                        },
                        {
                            id: 5,
                            name: 'Samsung mikroto\'lqin',
                            description: '25L, grill funksiyasi',
                            price: '1,500,000',
                            icon: 'fas fa-microchip'
                        },
                        {
                            id: 6,
                            name: 'Dyson changyutgich',
                            description: 'Kuchli so\'ruv, HEPA filtr',
                            price: '2,100,000',
                            icon: 'fas fa-broom'
                        },
                        {
                            id: 7,
                            name: 'Bosch mixer',
                            description: '1000W, 5 tezlik',
                            price: '850,000',
                            icon: 'fas fa-blender'
                        },
                        {
                            id: 8,
                            name: 'Nespresso kofe mashinasi',
                            description: 'Kapsula tizimi, 19 bar',
                            price: '1,800,000',
                            icon: 'fas fa-coffee'
                        }
                    ]
                }
            },
            methods: {
                toggleMobileMenu() {
                    this.mobileMenuOpen = !this.mobileMenuOpen;
                },
                openCategoryModal(category) {
                    this.selectedCategory = category;
                    this.showModal = true;
                },
                closeModal() {
                    this.showModal = false;
                    this.selectedCategory = null;
                },
                openCartModal() {
                    this.showCartModal = true;
                },
                closeCartModal() {
                    this.showCartModal = false;
                },
                removeFromCart(index) {
                    this.cart.splice(index, 1);
                },
                getTotalPrice() {
                    return this.cart.reduce((total, item) => {
                        return total + parseInt(item.price.replace(/,/g, ''));
                    }, 0).toLocaleString();
                },
                getCategoryProducts(categoryId) {
                    const categoryProducts = {
                        1: [
                            { id: 101, name: 'Samsung RF28K9070SG', description: 'No-frost, 28 cu.ft', price: '4,500,000', icon: 'fas fa-snowflake' },
                            { id: 102, name: 'LG LFXS26973S', description: 'Smart ThinQ, 26 cu.ft', price: '3,800,000', icon: 'fas fa-snowflake' },
                            { id: 103, name: 'Whirlpool WRB322DMBM', description: 'French Door, 22 cu.ft', price: '3,200,000', icon: 'fas fa-snowflake' }
                        ],
                        2: [
                            { id: 201, name: 'Samsung WF45K6500AV', description: '4.5 cu.ft, Steam', price: '2,800,000', icon: 'fas fa-tshirt' },
                            { id: 202, name: 'LG WM3900HWA', description: '4.5 cu.ft, TurboWash', price: '2,500,000', icon: 'fas fa-tshirt' },
                            { id: 203, name: 'Maytag MVWC465HW', description: '4.5 cu.ft, PowerWash', price: '2,200,000', icon: 'fas fa-tshirt' }
                        ],
                        3: [
                            { id: 301, name: 'Samsung QN85Q80CAFXZA', description: '85" QLED 4K Smart TV', price: '12,500,000', icon: 'fas fa-tv' },
                            { id: 302, name: 'LG OLED65C3PUA', description: '65" OLED 4K Smart TV', price: '8,900,000', icon: 'fas fa-tv' },
                            { id: 303, name: 'Sony XR-55A80L', description: '55" OLED 4K Smart TV', price: '6,800,000', icon: 'fas fa-tv' },
                            { id: 304, name: 'TCL 75C735', description: '75" QLED 4K Smart TV', price: '5,200,000', icon: 'fas fa-tv' },
                            { id: 305, name: 'Hisense 65U7K', description: '65" ULED 4K Smart TV', price: '4,500,000', icon: 'fas fa-tv' }
                        ],
                        4: [
                            { id: 401, name: 'Daikin FTXM35R', description: '12,000 BTU, Inverter', price: '2,900,000', icon: 'fas fa-wind' },
                            { id: 402, name: 'Mitsubishi MSZ-LN25VG', description: '9,000 BTU, Inverter', price: '2,200,000', icon: 'fas fa-wind' },
                            { id: 403, name: 'LG LP1419IVSM', description: '14,000 BTU, Dual Inverter', price: '3,100,000', icon: 'fas fa-wind' }
                        ],
                        5: [
                            { id: 501, name: 'Samsung MS23K3513AS', description: '0.9 cu.ft, Grill', price: '1,500,000', icon: 'fas fa-microchip' },
                            { id: 502, name: 'LG MS2036IB', description: '0.7 cu.ft, Smart Inverter', price: '1,200,000', icon: 'fas fa-microchip' },
                            { id: 503, name: 'Panasonic NN-SN936S', description: '2.2 cu.ft, Inverter', price: '1,800,000', icon: 'fas fa-microchip' }
                        ],
                        6: [
                            { id: 601, name: 'Dyson V15 Detect', description: 'Laser dust detection', price: '2,100,000', icon: 'fas fa-broom' },
                            { id: 602, name: 'Shark IZ300H', description: 'Cordless, 40 min runtime', price: '1,600,000', icon: 'fas fa-broom' },
                            { id: 603, name: 'Bissell ICONpet', description: 'Pet hair removal', price: '1,300,000', icon: 'fas fa-broom' }
                        ],
                        7: [
                            { id: 701, name: 'KitchenAid KSM150PSER', description: '5-Qt Stand Mixer', price: '850,000', icon: 'fas fa-blender' },
                            { id: 702, name: 'Bosch MUM4405', description: '1000W, 5 speeds', price: '750,000', icon: 'fas fa-blender' },
                            { id: 703, name: 'Hamilton Beach 62682', description: '6-Speed Hand Mixer', price: '450,000', icon: 'fas fa-blender' }
                        ],
                        8: [
                            { id: 801, name: 'Nespresso Vertuo Next', description: 'Kapsula tizimi, 19 bar', price: '1,800,000', icon: 'fas fa-coffee' },
                            { id: 802, name: 'Keurig K-Elite', description: 'Single serve, 8 sizes', price: '1,200,000', icon: 'fas fa-coffee' },
                            { id: 803, name: 'Breville Bambino Plus', description: 'Espresso machine', price: '2,500,000', icon: 'fas fa-coffee' }
                        ]
                    };
                    return categoryProducts[categoryId] || [];
                },
                addToCart(product) {
                    this.cart.push(product);
                    alert(`${product.name} savatga qo'shildi!`);
                },
                async sendOrder() {
                    if (!this.customerInfo.name || !this.customerInfo.phone || !this.customerInfo.address) {
                        alert('Iltimos, barcha maydonlarni to\'ldiring!');
                        return;
                    }
                    
                    if (this.cart.length === 0) {
                        alert('Savat bo\'sh!');
                        return;
                    }
                    
                    try {
                        const response = await fetch('/send-order', {
                            method: 'POST',
                            headers: {
                                'Content-Type': 'application/json',
                            },
                            body: JSON.stringify({
                                customer: this.customerInfo,
                                cart: this.cart,
                                total: this.getTotalPrice()
                            })
                        });
                        
                        const result = await response.json();
                        
                        if (result.success) {
                            alert('Buyurtma muvaffaqiyatli yuborildi! Tez orada siz bilan bog\'lanamiz.');
                            this.cart = [];
                            this.customerInfo = {
                                name: '',
                                phone: '',
                                address: ''
                            };
                            this.closeCartModal();
                        } else {
                            alert('Xatolik yuz berdi. Iltimos, qaytadan urinib ko\'ring.');
                        }
                    } catch (error) {
                        console.error('Error:', error);
                        alert('Xatolik yuz berdi. Iltimos, qaytadan urinib ko\'ring.');
                    }
                },
                submitForm() {
                    alert('Xabaringiz yuborildi! Tez orada siz bilan bog\'lanamiz.');
                    this.form = {
                        name: '',
                        email: '',
                        phone: '',
                        message: ''
                    };
                }
            }
        }).mount('#app');
    </script>
</body>
</html>
'''

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/send-order', methods=['POST'])
def send_order():
    try:
        data = request.get_json()
        
        # Buyurtma ma'lumotlarini tayyorlash
        order_message = f"🛒 *YANGI BUYURTMA*\n\n"
        order_message += f"👤 *Mijoz:* {data['customer']['name']}\n"
        order_message += f"📞 *Telefon:* {data['customer']['phone']}\n"
        order_message += f"📍 *Manzil:* {data['customer']['address']}\n\n"
        order_message += f"📦 *Mahsulotlar:*\n"
        
        for i, item in enumerate(data['cart'], 1):
            order_message += f"{i}. {item['name']}\n"
            order_message += f"   {item['description']}\n"
            order_message += f"   💰 {item['price']} so'm\n\n"
        
        order_message += f"💰 *Jami summa:* {data['total']} so'm\n\n"
        order_message += f"⏰ *Vaqt:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        
        # Telegram Bot API orqali yuborish
        telegram_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        
        payload = {
            'chat_id': CHAT_ID,
            'text': order_message,
            'parse_mode': 'Markdown'
        }
        
        response = requests.post(telegram_url, json=payload)
        
        if response.status_code == 200:
            return jsonify({'success': True, 'message': 'Buyurtma muvaffaqiyatli yuborildi!'})
        else:
            return jsonify({'success': False, 'message': 'Telegram yuborishda xatolik'})
            
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'success': False, 'message': 'Server xatoligi'})

if __name__ == '__main__':
    print("🚀 Maishiy Texnika sayti ishga tushmoqda...")
    print("📱 Telegram bot: @maishiy_texnika_bot")
    print("🌐 Sayt: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
