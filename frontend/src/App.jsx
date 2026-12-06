import { Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import RotaProtegida from './components/RotaProtegida'
import Carrinho from './pages/Carrinho'
import Catalogo from './pages/Catalogo'
import Cinturoes from './pages/Cinturoes'
import DetalheCinturao from './pages/DetalheCinturao'
import DetalheEvento from './pages/DetalheEvento'
import DetalheFaccao from './pages/DetalheFaccao'
import DetalheLutador from './pages/DetalheLutador'
import DetalhePedido from './pages/DetalhePedido'
import DetalheProduto from './pages/DetalheProduto'
import EmConstrucao from './pages/EmConstrucao'
import Eventos from './pages/Eventos'
import Faccoes from './pages/Faccoes'
import Lutadores from './pages/Lutadores'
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
import AdminTemaForm from './pages/admin/AdminTemaForm'
import AdminTemaLista from './pages/admin/AdminTemaLista'

const AREAS_DO_TEMA = ['eventos', 'lutadores', 'faccoes', 'cinturoes']

// As 6 telas mínimas do trabalho já têm rota; cada uma ganha conteúdo nas próximas etapas.
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Catalogo />} />
        <Route path="produtos/:id" element={<DetalheProduto />} />
        <Route path="carrinho" element={<Carrinho />} />
        <Route path="pedido/confirmado" element={<PedidoConfirmado />} />
        <Route path="eventos" element={<Eventos />} />
        <Route path="eventos/:id" element={<DetalheEvento />} />
        <Route path="lutadores" element={<Lutadores />} />
        <Route path="lutadores/:id" element={<DetalheLutador />} />
        <Route path="faccoes" element={<Faccoes />} />
        <Route path="faccoes/:id" element={<DetalheFaccao />} />
        <Route path="cinturoes" element={<Cinturoes />} />
        <Route path="cinturoes/:id" element={<DetalheCinturao />} />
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
          {/* A `key` separa as telas: trocar de área começa do zero. */}
          {AREAS_DO_TEMA.flatMap((area) => [
            <Route key={area} path={area} element={<AdminTemaLista key={area} recurso={area} />} />,
            <Route key={`${area}-novo`} path={`${area}/novo`} element={<AdminTemaForm key={`${area}-novo`} recurso={area} />} />,
            <Route key={`${area}-id`} path={`${area}/:id`} element={<AdminTemaForm key={`${area}-id`} recurso={area} />} />,
          ])}
        </Route>

        <Route path="*" element={<EmConstrucao titulo="Página não encontrada" />} />
      </Route>
    </Routes>
  )
}
