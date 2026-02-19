<script>
    import { auth } from '$lib/firebase/client';
    import { session } from '$lib/stores/session';
    import { signInWithEmailAndPassword } from 'firebase/auth';

    let email = '';
    let password = '';
    let isLoading = false;
    let error = null;

    async function handleLogin() {
        isLoading = true;
        error = null;
        try {
            const result = await signInWithEmailAndPassword(auth, email, password);
            await session.set({
                user: result.user,
                loggedIn: true,
                loading: false
            });
        } catch (e) {
            error = e.message;
        }
        isLoading = false;
    }
</script>

{#if $session.loading}
    <div class="flex min-h-screen items-center justify-center">
        <p class="text-gray-500">Loading...</p>
    </div>
{:else if $session.loggedIn}
    <!-- Dashboard tiles -->
    <div class="flex min-h-screen items-center justify-center">
        <div class="w-full max-w-2xl px-4">
            <h1 class="text-3xl font-bold text-center mb-10">Question Magic</h1>
            <div class="grid grid-cols-2 gap-6">
                <!-- Images tile -->
                <a href="/images" class="block rounded-xl shadow-lg overflow-hidden border border-gray-200 hover:shadow-xl transition-shadow">
                    <div class="h-48 overflow-hidden">
                        <img src="/tile-images.jpg" alt="Specimen" class="w-full h-full object-cover" />
                    </div>
                    <div class="bg-white p-4">
                        <h2 class="text-xl font-semibold">Images</h2>
                        <p class="text-gray-500 text-sm mt-1">Browse specimen images</p>
                    </div>
                </a>

                <!-- Question Review tile -->
                <a href="/review" class="block rounded-xl shadow-lg overflow-hidden border border-gray-200 hover:shadow-xl transition-shadow">
                    <div class="h-48 overflow-hidden">
                        <img src="/clipboard.jpg" alt="Question Review" class="w-full h-full object-cover" />
                    </div>
                    <div class="bg-white p-4">
                        <h2 class="text-xl font-semibold">Question Review</h2>
                        <p class="text-gray-500 text-sm mt-1">Review and manage questions</p>
                    </div>
                </a>
            </div>
        </div>
    </div>
{:else}
    <!-- Login form -->
    <div class="flex min-h-screen items-center justify-center">
        <div class="w-full max-w-md space-y-8 p-4">
            <div class="text-center">
                <h2 class="text-3xl font-bold">Sign in to Question Magic</h2>
            </div>

            <form class="space-y-4" on:submit|preventDefault={handleLogin}>
                {#if error}
                    <div class="bg-red-100 text-red-700 p-3 rounded">
                        {error}
                    </div>
                {/if}

                <div>
                    <label for="email" class="block text-sm font-medium">
                        Email address
                    </label>
                    <input
                        id="email"
                        type="email"
                        bind:value={email}
                        required
                        class="mt-1 block w-full rounded border p-2"
                    />
                </div>

                <div>
                    <label for="password" class="block text-sm font-medium">
                        Password
                    </label>
                    <input
                        id="password"
                        type="password"
                        bind:value={password}
                        required
                        class="mt-1 block w-full rounded border p-2"
                    />
                </div>

                <button
                    type="submit"
                    disabled={isLoading}
                    class="w-full rounded bg-blue-600 py-2 px-4 text-white hover:bg-blue-700 disabled:opacity-50"
                >
                    {isLoading ? 'Loading...' : 'Sign in'}
                </button>
            </form>
        </div>
    </div>
{/if}
