import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import RotaProtegida from './components/RotaProtegida'
import Carrinho from './pages/Carrinho'
import Catalogo from './pages/Catalogo'
import DetalheProduto from './pages/DetalheProduto'
import EmConstrucao from './pages/EmConstrucao'
import Login from './pages/Login'
import PedidoConfirmado from './pages/PedidoConfirmado'
import Cadastro from './pages/Cadastro'
import PainelAdmin from './pages/admin/PainelAdmin'
import AdminCategorias from './pages/admin/AdminCategorias'
import AdminProdutos from './pages/admin/AdminProdutos'
import AdminProdutoForm from './pages/admin/AdminProdutoForm'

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
          <Route path="meus-pedidos" element={<EmConstrucao titulo="Meus pedidos" />} />
        </Route>

        <Route path="admin" element={<RotaProtegida somenteAdmin />}>
          <Route index element={<PainelAdmin />} />
          <Route path="categorias" element={<AdminCategorias />} />
          <Route path="produtos" element={<AdminProdutos />} />
          <Route path="produtos/novo" element={<AdminProdutoForm />} />
          <Route path="produtos/:id" element={<AdminProdutoForm />} />
        </Route>

        <Route path="*" element={<EmConstrucao titulo="Página não encontrada" />} />
      </Route>
    </Routes>
  )
}
