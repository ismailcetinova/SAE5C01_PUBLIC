<?php
require_once 'ControllerPrincipal.php';

$action = "accueil";

if ($_SERVER["REQUEST_METHOD"] == "POST") {
if (isset($_POST['action'])){
    $action = $_POST['action'];
}
}else if($_SERVER["REQUEST_METHOD"] == "GET"){
if (isset($_GET['action'])){
    $action = $_GET['action'];
}
}

// Appel de la méthode statique $action de ControllerPrincipal
if (method_exists('ControllerPrincipal', $action)) {
    ControllerPrincipal::$action();
}else{
    ControllerPrincipal::error("Page introuvable");
}
?>