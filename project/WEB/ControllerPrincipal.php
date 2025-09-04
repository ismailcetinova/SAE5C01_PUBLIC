<?php
    ini_set('display_errors', 'on');
    session_start();

/**
 * La classe ControllerPrincipal sert de contrôleur principal pour l'application web.
 * Elle gère les différentes actions de l'utilisateur, telles que la connexion, l'inscription,
 * l'affichage de la page d'accueil, la recherche, et la gestion de la naturothèque.
 */

    class ControllerPrincipal {
        public static function testMongoDB() : void {
            require_once '../controllers/AuthController.php';
            $authController = new AuthController();
            $authController->testMongo();
            echo "Bonjour";
            ControllerPrincipal::afficheVue('view.php');
        }

        private static function afficheVue(string $cheminVue, array $parametres = []) : void {
            extract($parametres); // Crée des variables à partir du tableau $parametres
            require "../views/$cheminVue"; // Charge la vue
        }
}
?>
