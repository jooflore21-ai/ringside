import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import RotaProtegida from './components/RotaProtegida'
import Carrinho from './pages/Carrinho'
import Catalogo from './pages/Catalogo'
import DetalhePedido from './pages/DetalhePedido'
import DetalheProduto from './pages/DetalheProduto'
import EmConstrucao from './pages/EmConstrucao'
import Login from './pages/Login'
import MeusPedidos from './pages/MeusPedidos'
import Perfil from './pages/Perfil'
import PedidoConfirmado from './pages/PedidoConfirmado'
import Cadastro from './pages/Cadastro'
import PainelAdmin from './pages/admin/PainelAdmin'
import AdminCategorias from './pages/admin/AdminCategorias'
import AdminProdutos from './pages/admin/AdminProdutos'
import AdminProdutoForm from './pages/admin/AdminProdutoForm'
import AdminPedidos from './pages/admin/AdminPedidos'

// As 6 telas mínimas do trabalho já têm rota; cada uma ganha conteúdo nas próximas etapas.
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Catalogo />} />
        <Route path="produtos/:id" element={<DetalheProduto />} />
        <Route path="carrinho" element={<Carrinho />} />
        <Route path="pedido/confirmado" element={<PedidoConfirmado />} />
        <Route path="login" element={<Login />} />
        <Route path="cadastro" element={<Cadastro />} />

        <Route element={<RotaProtegida />}>
          <Route path="meus-pedidos" element={<MeusPedidos />} />
          <Route path="meus-pedidos/:id" element={<DetalhePedido />} />
          <Route path="perfil" element={<Perfil />} />
        </Route>

        <Route path="admin" element={<RotaProtegida somenteAdmin />}>
          <Route index element={<PainelAdmin />} />
          <Route path="categorias" element={<AdminCategorias />} />
          <Route path="produtos" element={<AdminProdutos />} />
          <Route path="pedidos" element={<AdminPedidos />} />
          <Route path="pedidos/:id" element={<DetalhePedido admin />} />
          <Route path="produtos/novo" element={<AdminProdutoForm />} />
          <Route path="produtos/:id" element={<AdminProdutoForm />} />
        </Route>

        <Route path="*" element={<EmConstrucao titulo="Página não encontrada" />} />
      </Route>
    </Routes>
  )
}
